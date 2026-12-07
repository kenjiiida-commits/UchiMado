"""記録画面：日ごとの成績と、苦手なキー"""

import html

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (QHBoxLayout, QHeaderView, QLabel, QPushButton, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from uchimado.core import lessons, records
from uchimado.widgets.keyboard_widget import KeyboardWidget


class DailyChart(QWidget):
    """最近14日の最高 文字/分 の棒グラフ"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.values = []
        self.setMinimumHeight(130)

    def set_values(self, values):
        self.values = values
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.values:
            return
        top_pad, bottom_pad = 22, 22
        h = self.height() - top_pad - bottom_pad
        n = len(self.values)
        slot = self.width() / n
        vmax = max([v for _, v in self.values] + [60])
        f = QFont()
        f.setPixelSize(11)
        p.setFont(f)
        for i, (d, v) in enumerate(self.values):
            x = i * slot + slot * 0.18
            bw = slot * 0.64
            bh = h * v / vmax
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#4a90d9") if v else QColor("#e6e6e6"))
            p.drawRoundedRect(QRectF(x, top_pad + h - max(bh, 3), bw, max(bh, 3)), 3, 3)
            p.setPen(QColor("#666"))
            p.drawText(QRectF(i * slot, self.height() - bottom_pad + 3, slot, bottom_pad),
                       Qt.AlignHCenter | Qt.AlignTop, d[8:].lstrip("0") + "日")
            if v:
                p.drawText(QRectF(i * slot, top_pad + h - bh - 18, slot, 16),
                           Qt.AlignCenter, f"{v:.0f}")
        p.end()


class RecordScreen(QWidget):
    back = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        v = QVBoxLayout(self)
        v.setContentsMargins(24, 16, 24, 16)
        top = QHBoxLayout()
        t = QLabel("記録")
        t.setObjectName("appTitle")
        top.addWidget(t)
        top.addStretch()
        b = QPushButton("ホームへ（Esc）")
        b.clicked.connect(self.back.emit)
        top.addWidget(b)
        v.addLayout(top)
        self.summary = QLabel()
        self.summary.setObjectName("numbers")
        v.addWidget(self.summary)
        cap1 = QLabel("最近14日の最高 文字/分")
        cap1.setObjectName("section")
        v.addWidget(cap1)
        self.chart = DailyChart()
        v.addWidget(self.chart)
        cap2 = QLabel("苦手なキー（赤いほど、よく間違えています）")
        cap2.setObjectName("section")
        v.addWidget(cap2)
        self.weak = QLabel()
        v.addWidget(self.weak)
        self.keyboard = KeyboardWidget()
        self.keyboard.setMinimumHeight(170)
        self.keyboard.setMaximumHeight(230)
        v.addWidget(self.keyboard)
        cap3 = QLabel("最近の練習")
        cap3.setObjectName("section")
        v.addWidget(cap3)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["日時", "練習", "文字/分", "正確さ", "★"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setMinimumHeight(150)
        v.addWidget(self.table, 1)

    def refresh(self, data, layout_name):
        ss = data["sessions"]
        best = max((s["cpm"] for s in ss), default=0)
        mins = sum(s["seconds"] for s in ss) / 60
        self.summary.setText(
            f"練習した日 <b>{records.practice_days(data)}</b>日　"
            f"練習した回数 <b>{len(ss)}</b>回　合計 <b>{mins:.0f}</b>分　"
            f"いちばん速かった記録 <b>{best:.0f}</b> 文字/分")
        self.chart.set_values(records.daily_best(data))
        weak = records.weak_keys(data["keys"], n=8, min_total=5)
        if weak:
            self.weak.setText("苦手キー：" + "　".join(
                f"<b>{html.escape('スペース' if c == ' ' else c.upper())}</b>（{r:.0f}%）"
                for c, r, _, _ in weak))
        else:
            self.weak.setText("まだ記録が少ないので、苦手キーは出ていません。")
        self.keyboard.set_layout(layout_name)
        self.keyboard.set_heat_from_chars(records.miss_rates(data["keys"], min_total=5))
        recent = list(reversed(ss[-30:]))
        self.table.setRowCount(len(recent))
        for r, s in enumerate(recent):
            st = lessons.ALL.get(s["stage"])
            name = st.title if st else s["stage"]
            vals = [f"{s['date'][5:]} {s.get('time', '')}", name, f"{s['cpm']:.0f}",
                    f"{s['accuracy']:.0f}%", "★" * s.get("stars", 0)]
            for c, val in enumerate(vals):
                it = QTableWidgetItem(val)
                it.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(r, c, it)

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.back.emit()
        else:
            super().keyPressEvent(e)
