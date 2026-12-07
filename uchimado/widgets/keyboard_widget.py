"""画面に出すキーボード

・キーは担当の指の色で塗り分ける
・次に押すキーをオレンジで光らせる（Shift が要るときは Shift も）
・間違えたキーを一瞬赤くする
・記録画面では、間違えやすさで赤く塗る（ヒートマップ）
"""

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from uchimado.core import layouts

TARGET = QColor("#ff7a1a")
MISS = QColor("#e53935")
BORDER = QColor("#8a8f98")


class KeyboardWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout_name = "jp"
        self.targets = set()
        self.miss_kid = None
        self.heat = None          # {キーの名前: 0.0〜1.0}
        self.colored = True       # 指の色で塗るか
        self._miss_timer = QTimer(self, singleShot=True, interval=280)
        self._miss_timer.timeout.connect(self._clear_miss)
        self.setMinimumSize(560, 190)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    # --- 外から呼ぶ ---
    def set_layout(self, name):
        self.layout_name = name
        self.miss_kid = None
        self.update()

    def set_target_char(self, ch):
        kids, _ = layouts.keys_for_char(self.layout_name, ch) if ch else ([], "")
        self.targets = set(kids)
        self.update()

    def flash_miss(self, ch):
        info = layouts.char_map(self.layout_name).get(ch)
        if not info and ch and ch.isalpha():
            info = layouts.char_map(self.layout_name).get(ch.lower())
        if info:
            self.miss_kid = info[0]
            self._miss_timer.start()
            self.update()

    def set_heat_from_chars(self, rates: dict):
        """{文字: 間違い率} からヒートマップを作る"""
        cmap = layouts.char_map(self.layout_name)
        heat = {}
        for ch, r in rates.items():
            info = cmap.get(ch)
            if info:
                heat[info[0]] = max(heat.get(info[0], 0), r)
        self.heat = heat
        self.update()

    def _clear_miss(self):
        self.miss_kid = None
        self.update()

    # --- 描く ---
    def heightForWidth(self, w):
        return int(w * 5.3 / 15.4)

    def hasHeightForWidth(self):
        return True

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rows = layouts.rows(self.layout_name)
        unit = min(self.width() / 15.2, self.height() / 5.25)
        total_w = unit * 15.0
        x0 = (self.width() - total_w) / 2
        y0 = (self.height() - unit * 5.0) / 2
        gap = max(2.0, unit * 0.07)
        for r, row in enumerate(rows):
            x = x0
            for key in row:
                rect = QRectF(x + gap / 2, y0 + r * unit + gap / 2,
                              key.width * unit - gap, unit - gap)
                self._draw_key(p, rect, key, unit)
                x += key.width * unit
        p.end()

    def _draw_key(self, p, rect, key, unit):
        base = QColor(layouts.FINGER_COLORS.get(key.finger, "#e4e4e4"))
        if not self.colored:
            base = QColor("#f2f2f2")
        text_color = QColor("#333")
        border = QPen(BORDER, 1)
        if self.heat is not None:
            v = self.heat.get(key.kid)
            if v is None:
                base = QColor("#f4f4f4")
            else:
                v = min(1.0, v * 2.5)   # 20% 間違えたら半分くらいの赤
                base = QColor(int(255 - 25 * v), int(245 - 175 * v), int(240 - 180 * v))
        if key.kid in self.targets:
            base = TARGET
            text_color = QColor("white")
            border = QPen(QColor("#b34700"), 2.5)
        if key.kid == self.miss_kid:
            base = MISS
            text_color = QColor("white")
        p.setPen(border)
        p.setBrush(base)
        p.drawRoundedRect(rect, unit * 0.12, unit * 0.12)

        p.setPen(text_color)
        f = QFont()
        is_char_key = bool(key.normal) and key.kid != "space"
        if is_char_key and not key.normal.isalpha():
            # 記号のキー：上に Shift の文字、下にふつうの文字
            f.setPixelSize(max(8, int(unit * 0.26)))
            p.setFont(f)
            top = QRectF(rect.left(), rect.top() + rect.height() * 0.05, rect.width(), rect.height() * 0.45)
            bot = QRectF(rect.left(), rect.top() + rect.height() * 0.48, rect.width(), rect.height() * 0.45)
            p.drawText(top, Qt.AlignCenter, key.shift)
            f.setPixelSize(max(9, int(unit * 0.32)))
            p.setFont(f)
            p.drawText(bot, Qt.AlignCenter, key.label)
        else:
            size = 0.4 if is_char_key else 0.22
            f.setPixelSize(max(8, int(unit * size)))
            f.setBold(is_char_key)
            p.setFont(f)
            p.drawText(rect, Qt.AlignCenter, key.label)

        if key.normal in layouts.BUMP_KEYS:
            # F と J の出っ張り
            w = rect.width() * 0.3
            y = rect.bottom() - rect.height() * 0.16
            p.setPen(QPen(text_color, max(1.5, unit * 0.05)))
            p.drawLine(int(rect.center().x() - w / 2), int(y), int(rect.center().x() + w / 2), int(y))
