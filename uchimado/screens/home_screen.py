"""ホーム画面：ステージを選ぶ"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
                               QPushButton, QVBoxLayout, QWidget)

from uchimado import APP_NAME, VERSION
from uchimado.core import layouts, lessons, records


def star_text(n):
    return "★" * n + "☆" * (3 - n)


class HomeScreen(QWidget):
    start_stage = Signal(str)
    show_records = Signal()
    layout_changed = Signal(str)      # auto / jp / us
    open_mojimado = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.stage_buttons = {}
        self._build()

    def _build(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(24, 16, 24, 16)
        v.setSpacing(10)

        top = QHBoxLayout()
        title = QLabel(f"{APP_NAME}<span style='font-size:13px;color:#888'>　v{VERSION}</span>")
        title.setObjectName("appTitle")
        top.addWidget(title)
        top.addStretch()
        top.addWidget(QLabel("キーボード："))
        self.layout_combo = QComboBox()
        self.layout_combo.addItem("自動", "auto")
        self.layout_combo.addItem(layouts.LAYOUT_NAMES["jp"], "jp")
        self.layout_combo.addItem(layouts.LAYOUT_NAMES["us"], "us")
        self.layout_combo.currentIndexChanged.connect(
            lambda _: self.layout_changed.emit(self.layout_combo.currentData()))
        top.addWidget(self.layout_combo)
        rec_btn = QPushButton("記録を見る")
        rec_btn.clicked.connect(self.show_records.emit)
        top.addWidget(rec_btn)
        v.addLayout(top)

        self.layout_note = QLabel()
        self.layout_note.setObjectName("note")
        v.addWidget(self.layout_note)

        # 日本語入力のお知らせ（使えないときだけ出す）
        self.banner = QFrame()
        self.banner.setObjectName("banner")
        bh = QHBoxLayout(self.banner)
        self.banner_text = QLabel()
        self.banner_text.setWordWrap(True)
        bh.addWidget(self.banner_text, 1)
        self.banner_btn = QPushButton("もじ窓で設定する")
        self.banner_btn.clicked.connect(self.open_mojimado.emit)
        bh.addWidget(self.banner_btn)
        v.addWidget(self.banner)

        grid = QGridLayout()
        grid.setSpacing(10)
        for i, st in enumerate(lessons.STAGES):
            b = self._stage_button(st)
            grid.addWidget(b, i // 2, i % 2)
        v.addLayout(grid)

        sp = QLabel("とくべつモード")
        sp.setObjectName("section")
        v.addWidget(sp)
        sg = QHBoxLayout()
        for st in lessons.SPECIAL:
            sg.addWidget(self._stage_button(st, special=True))
        v.addLayout(sg)

        v.addStretch()
        self.today = QLabel()
        self.today.setObjectName("today")
        v.addWidget(self.today)

    def _stage_button(self, st, special=False):
        b = QPushButton()
        b.setObjectName("specialCard" if special else "stageCard")
        b.setCursor(Qt.PointingHandCursor)
        b.setMinimumHeight(84)
        b.clicked.connect(lambda _=False, sid=st.sid: self.start_stage.emit(sid))
        self.stage_buttons[st.sid] = (b, st)
        return b

    def refresh(self, data, layout_setting, layout_name, layout_source, jp_ready, mojimado_ok):
        for sid, (b, st) in self.stage_buttons.items():
            best = data["best"].get(sid, {})
            head = f"{st.number}　{st.title}" if st.number else st.title
            score = f"{star_text(best.get('stars', 0))}　最高 {best.get('cpm', 0):.0f} 文字/分"
            b.setText(f"{head}\n{st.desc}\n{score}")
        idx = self.layout_combo.findData(layout_setting)
        self.layout_combo.blockSignals(True)
        self.layout_combo.setCurrentIndex(max(0, idx))
        self.layout_combo.blockSignals(False)
        if layout_setting == "auto":
            self.layout_note.setText(
                f"いまのキーボード：{layouts.LAYOUT_NAMES[layout_name]}（{layout_source}）")
        else:
            self.layout_note.setText(f"いまのキーボード：{layouts.LAYOUT_NAMES[layout_name]}（手で選びました）")

        self.banner.setVisible(not jp_ready)
        if mojimado_ok:
            self.banner_text.setText(
                "日本語入力（Mozc）がまだ使えないようです。タイピング練習はこのままできますが、"
                "ふだん日本語を打つために、もじ窓で設定しておきましょう。")
            self.banner_btn.setText("もじ窓で設定する")
        else:
            self.banner_text.setText(
                "日本語入力（Mozc）がまだ使えないようです。タイピング練習はこのままできます。"
                "設定には、窓シリーズの「もじ窓」が便利です。")
            self.banner_btn.setText("もじ窓を入手する")

        t = records.today_summary(data)
        days = records.practice_days(data)
        if t["count"]:
            self.today.setText(
                f"きょう：{t['count']}回・{t['minutes']:.0f}分　最高 {t['best_cpm']:.0f} 文字/分"
                f"　｜　これまでに練習した日：{days}日")
        else:
            self.today.setText(f"きょうはまだ練習していません。1回だけでもやってみましょう！"
                               f"　｜　これまでに練習した日：{days}日")
