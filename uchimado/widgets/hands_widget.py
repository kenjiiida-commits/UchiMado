"""両手の絵。次に使う指を光らせる"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QTransform
from PySide6.QtWidgets import QSizePolicy, QWidget

from uchimado.core import layouts

ACTIVE = QColor("#ff7a1a")

# 左手の指（小指→人差し指）の (x位置, 長さ) を 0〜1 で
_FINGERS = [("5", 0.06, 0.55), ("4", 0.27, 0.82), ("3", 0.48, 0.95), ("2", 0.69, 0.80)]


class HandsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.active = ""
        self.setMinimumHeight(120)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    def set_finger(self, finger: str):
        self.active = finger
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        h = self.height() - 8
        hand_w = h * 0.95
        gap = h * 1.1
        total = hand_w * 2 + gap
        x0 = (self.width() - total) / 2
        self._hand(p, QRectF(x0, 4, hand_w, h), "L")
        self._hand(p, QRectF(x0 + hand_w + gap, 4, hand_w, h), "R")
        p.end()

    def _hand(self, p, box, side):
        p.save()
        if side == "R":
            # 左手の絵を左右反転して右手にする
            t = QTransform()
            t.translate(box.left() + box.width(), box.top())
            t.scale(-1, 1)
            p.setTransform(t)
        else:
            p.translate(box.left(), box.top())
        w, h = box.width(), box.height()
        fw = w * 0.18
        pen = QPen(QColor("#8a8f98"), 1.2)
        p.setPen(pen)
        # 指（てのひらより先に描いて、根元をてのひらで隠す）
        for name, fx, flen in _FINGERS:
            fid = side + name
            color = ACTIVE if self.active == fid else QColor(layouts.FINGER_COLORS[fid])
            top = h * 0.5 - flen * h * 0.46
            p.setBrush(color)
            p.drawRoundedRect(QRectF(w * fx, top, fw, h * 0.62 - top), fw / 2, fw / 2)
        # 親指
        thumb_color = ACTIVE if self.active == "TH" else QColor(layouts.FINGER_COLORS["TH"])
        p.setBrush(thumb_color)
        p.save()
        p.translate(QPointF(w * 0.80, h * 0.78))
        p.rotate(50)
        p.drawRoundedRect(QRectF(-fw / 2, -h * 0.45, fw, h * 0.45), fw / 2, fw / 2)
        p.restore()
        # てのひら
        p.setBrush(QColor("#fbe9dc"))
        p.drawRoundedRect(QRectF(w * 0.03, h * 0.48, w * 0.86, h * 0.5), w * 0.14, w * 0.14)
        p.restore()
        # ラベル
        p.setPen(QColor("#666"))
        f = QFont()
        f.setPixelSize(max(10, int(h * 0.13)))
        p.setFont(f)
        p.drawText(QRectF(box.left(), box.top() + h * 0.6, box.width() * 0.92, h * 0.34),
                   Qt.AlignCenter, "左手" if side == "L" else "右手")
