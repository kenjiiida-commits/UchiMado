"""練習画面（いちばん大事な画面）

日本語入力（Mozc）を通さず、押されたキーを1つずつ受け取って判定する。
そのため、この画面では日本語入力をオフにしている（WA_InputMethodEnabled）。
"""

import html
import time
import unicodedata

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                               QVBoxLayout, QWidget)

from uchimado.core import layouts, lessons, records
from uchimado.core.romaji import Matcher
from uchimado.widgets.hands_widget import HandsWidget
from uchimado.widgets.keyboard_widget import KeyboardWidget


def key_char(event):
    """押されたキーの文字。文字でないキーなら None"""
    t = event.text()
    if t:
        t = unicodedata.normalize("NFKC", t)
        if len(t) == 1 and t.isprintable():
            return t
    k = event.key()
    if Qt.Key_A <= k <= Qt.Key_Z:
        c = chr(k).lower()
        return c.upper() if event.modifiers() & Qt.ShiftModifier else c
    if Qt.Key_0 <= k <= Qt.Key_9:
        return chr(k)
    if k == Qt.Key_Space:
        return " "
    return None


class PracticeScreen(QWidget):
    finished = Signal(dict)
    back = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("practice")
        self.setFocusPolicy(Qt.StrongFocus)
        # ここが大事：日本語入力を通さずにキーを受け取る
        self.setAttribute(Qt.WA_InputMethodEnabled, False)
        self.layout_name = "jp"
        self.stage = None
        self.problems = []
        self.idx = 0
        self.matcher = None
        self._build()
        self._timer = QTimer(self, interval=500)
        self._timer.timeout.connect(self._update_stats)

    # ---------- 画面づくり ----------
    def _build(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(18, 12, 18, 12)
        v.setSpacing(8)

        top = QHBoxLayout()
        self.title = QLabel()
        self.title.setObjectName("stageTitle")
        top.addWidget(self.title)
        top.addStretch()
        self.stats = QLabel()
        self.stats.setObjectName("liveStats")
        top.addWidget(self.stats)
        quit_btn = QPushButton("やめる（Esc）")
        quit_btn.setFocusPolicy(Qt.NoFocus)
        quit_btn.clicked.connect(self.back.emit)
        top.addWidget(quit_btn)
        v.addLayout(top)

        card = QFrame()
        card.setObjectName("problemCard")
        cv = QVBoxLayout(card)
        cv.setSpacing(2)
        self.display = QLabel()
        self.display.setObjectName("display")
        self.display.setAlignment(Qt.AlignCenter)
        self.display.setWordWrap(True)
        self.kana = QLabel()
        self.kana.setObjectName("kana")
        self.kana.setAlignment(Qt.AlignCenter)
        self.kana.setWordWrap(True)
        self.romaji = QLabel()
        self.romaji.setObjectName("romaji")
        self.romaji.setAlignment(Qt.AlignCenter)
        self.romaji.setWordWrap(True)
        self.hint = QLabel()
        self.hint.setObjectName("hint")
        self.hint.setAlignment(Qt.AlignCenter)
        for w in (self.display, self.kana, self.romaji, self.hint):
            cv.addWidget(w)
        v.addWidget(card)

        self.meaning = QLabel()
        self.meaning.setObjectName("meaning")
        self.meaning.setWordWrap(True)
        self.meaning.setMinimumHeight(58)
        self.meaning.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        v.addWidget(self.meaning)

        self.keyboard = KeyboardWidget()
        v.addWidget(self.keyboard, 1)

        bottom = QHBoxLayout()
        self.hands = HandsWidget()
        self.hands.setFixedHeight(130)
        bottom.addWidget(self.hands, 1)
        v.addLayout(bottom)
        self.finger_label = QLabel()
        self.finger_label.setObjectName("finger")
        self.finger_label.setAlignment(Qt.AlignCenter)
        v.addWidget(self.finger_label)

    # ---------- 練習のはじめ ----------
    def start(self, sid: str, layout_name: str):
        self.stage = lessons.ALL[sid]
        self.layout_name = layout_name
        self.keyboard.set_layout(layout_name)
        self.problems = lessons.make_problems(sid)
        self.idx = 0
        self.chars = 0
        self.misses = 0
        self.key_stats = {}
        self.t_start = None
        self.t_end = None
        has_meaning = sid in ("shiho", "linux")
        self.meaning.setVisible(has_meaning)
        self.meaning.setText("打ち終わると、ここに意味が出ます。" if has_meaning else "")
        title = f"{self.stage.number}　{self.stage.title}" if self.stage.number else self.stage.title
        self.title.setText(title)
        if not self.problems:
            self.display.setText("問題が見つかりませんでした")
            self.kana.setText("辞書ファイル（/usr/share/mado-jisho/）を確かめてください")
            self.romaji.setText("")
            return
        self._load_problem()
        self._update_stats()
        self.hint.setText("最初のキーを押すと、時間をはかり始めます")
        self.setFocus()

    def _load_problem(self):
        p = self.problems[self.idx]
        self.matcher = Matcher(p.reading)
        self._refresh()

    # ---------- キーを受け取る ----------
    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self._timer.stop()
            self.back.emit()
            return
        if not self.matcher or self.matcher.done:
            return
        ch = key_char(e)
        if ch is None:
            return   # Shift などはそのまま
        if self.t_start is None:
            self.t_start = time.perf_counter()
            self._timer.start()
            self.hint.setText("")
        expected = self.matcher.next_char()
        if self.matcher.feed(ch):
            self.chars += 1
            self._count(ch.lower() if ch.isalpha() else ch, "ok")
            if self.matcher.done:
                self._problem_done()
            else:
                self._refresh()
        else:
            self.misses += 1
            self._count(expected, "ng")
            self.keyboard.flash_miss(ch)
            self._update_stats()

    def _count(self, ch, kind):
        if not ch:
            return
        st = self.key_stats.setdefault(ch, {"ok": 0, "ng": 0})
        st[kind] += 1

    def _problem_done(self):
        p = self.problems[self.idx]
        if self.meaning.isVisible():
            subj = f"<span style='color:#7a5c00'>【{html.escape(p.subject)}】</span>" if p.subject else ""
            mean = html.escape(p.meaning) if p.meaning else "（意味はまだ入っていません）"
            self.meaning.setText(f"<b style='font-size:17px'>{html.escape(p.display)}</b>　{subj}<br>{mean}")
        self.idx += 1
        if self.idx >= len(self.problems):
            self._finish()
            return
        self._load_problem()
        self._update_stats()

    def _finish(self):
        self.t_end = time.perf_counter()
        self._timer.stop()
        res = self.result()
        self.finished.emit(res)

    # ---------- 数字 ----------
    def elapsed(self):
        if self.t_start is None:
            return 0.0
        end = self.t_end or time.perf_counter()
        return max(0.001, end - self.t_start)

    def result(self):
        sec = self.elapsed()
        cpm = self.chars / (sec / 60) if sec > 0 else 0
        total = self.chars + self.misses
        acc = 100.0 * self.chars / total if total else 0
        return {
            "stage": self.stage.sid,
            "title": self.title.text(),
            "chars": self.chars,
            "misses": self.misses,
            "seconds": sec,
            "cpm": cpm,
            "accuracy": acc,
            "stars": records.stars(cpm, acc),
            "key_stats": self.key_stats,
        }

    def _update_stats(self):
        r = self.result()
        self.stats.setText(
            f"<b>{r['cpm']:.0f}</b> 文字/分　正確さ <b>{r['accuracy']:.0f}%</b>　"
            f"{min(self.idx + 1, len(self.problems))} / {len(self.problems)} 問")

    # ---------- 表示 ----------
    def _refresh(self):
        p = self.problems[self.idx]
        m = self.matcher
        # 英字だけの問題（ステージ1・2など）は、下のローマ字と同じなので大きい文字を出さない
        self.display.setVisible(not (p.display == p.reading and p.display.isascii()))
        self.display.setText(html.escape(p.display))
        reading_differs = p.reading != p.display
        if reading_differs:
            done = m.kana_done()
            r = p.reading
            self.kana.setText(
                f"<span style='color:#b0b0b0'>{html.escape(r[:done])}</span>{html.escape(r[done:])}")
            self.kana.show()
        else:
            self.kana.hide()
        g = m.guide()
        nxt = g[:1]
        rest = g[1:]
        shown_next = "␣" if nxt == " " else html.escape(nxt)
        self.romaji.setText(
            f"<span style='color:#9aa5b1'>{html.escape(m.typed)}</span>"
            f"<span style='background:#ff7a1a;color:white'>{shown_next}</span>"
            f"<span style='color:#2d3a4a'>{html.escape(rest)}</span>")
        self.keyboard.set_target_char(nxt)
        _, finger = layouts.keys_for_char(self.layout_name, nxt)
        self.hands.set_finger(finger)
        name = layouts.FINGER_NAMES.get(finger, "")
        label = "スペース" if nxt == " " else nxt.upper()
        shift = layouts.char_map(self.layout_name).get(nxt, (None, False, ""))[1]
        extra = "（Shift を押しながら）" if shift else ""
        self.finger_label.setText(f"次は <b>{html.escape(label)}</b>{extra}　→　<b>{name}</b>" if name else "")
