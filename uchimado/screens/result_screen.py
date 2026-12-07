"""結果画面"""

import html

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from uchimado.core import lessons, records
from uchimado.screens.home_screen import star_text
from uchimado.widgets.keyboard_widget import KeyboardWidget

PRAISE = {
    0: "まずは正確さを大事に。ゆっくりで大丈夫です",
    1: "よくできました！この調子で続けましょう",
    2: "すばらしい！指が覚えてきています",
    3: "名人級です！次のステージへ進みましょう",
}


class ResultScreen(QWidget):
    again = Signal(str)
    next_stage = Signal(str)
    home = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sid = ""
        v = QVBoxLayout(self)
        v.setContentsMargins(30, 20, 30, 20)
        v.setSpacing(10)
        self.title = QLabel()
        self.title.setObjectName("stageTitle")
        v.addWidget(self.title)
        self.stars = QLabel()
        self.stars.setObjectName("bigStars")
        self.stars.setAlignment(Qt.AlignCenter)
        v.addWidget(self.stars)
        self.praise = QLabel()
        self.praise.setAlignment(Qt.AlignCenter)
        self.praise.setObjectName("praise")
        v.addWidget(self.praise)
        self.numbers = QLabel()
        self.numbers.setObjectName("numbers")
        self.numbers.setAlignment(Qt.AlignCenter)
        v.addWidget(self.numbers)
        self.weak = QLabel()
        self.weak.setObjectName("weak")
        self.weak.setAlignment(Qt.AlignCenter)
        self.weak.setWordWrap(True)
        v.addWidget(self.weak)
        self.keyboard = KeyboardWidget()
        v.addWidget(self.keyboard, 1)

        h = QHBoxLayout()
        h.addStretch()
        b1 = QPushButton("もう一回（Enter）")
        b1.setObjectName("primary")
        b1.clicked.connect(lambda: self.again.emit(self.sid))
        self.b_next = QPushButton("次のステージへ")
        self.b_next.clicked.connect(lambda: self.next_stage.emit(self.sid))
        b3 = QPushButton("ホームへ（Esc）")
        b3.clicked.connect(self.home.emit)
        for b in (b1, self.b_next, b3):
            h.addWidget(b)
        h.addStretch()
        v.addLayout(h)

    def show_result(self, res, layout_name):
        self.sid = res["stage"]
        self.title.setText(f"結果：{html.escape(res['title'])}")
        self.stars.setText(star_text(res["stars"]))
        self.praise.setText(PRAISE[res["stars"]])
        m, s = divmod(int(res["seconds"]), 60)
        self.numbers.setText(
            f"<b style='font-size:30px'>{res['cpm']:.0f}</b> 文字/分　　"
            f"正確さ <b style='font-size:30px'>{res['accuracy']:.0f}%</b>　　"
            f"時間 {m}分{s:02d}秒　（打った文字 {res['chars']}・まちがい {res['misses']}）")
        weak = records.weak_keys(res["key_stats"], n=5, min_total=2)
        if weak:
            items = "　".join(f"<b>{html.escape('スペース' if c == ' ' else c.upper())}</b>（{r:.0f}%）"
                             for c, r, _, _ in weak)
            self.weak.setText(f"今回の苦手キー：{items}")
        else:
            self.weak.setText("今回は苦手なキーはありませんでした！")
        self.keyboard.set_layout(layout_name)
        self.keyboard.set_heat_from_chars(records.miss_rates(res["key_stats"], min_total=1))
        ids = [st.sid for st in lessons.STAGES]
        self.b_next.setVisible(self.sid in ids and ids.index(self.sid) < len(ids) - 1)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.again.emit(self.sid)
        elif e.key() == Qt.Key_Escape:
            self.home.emit()
        else:
            super().keyPressEvent(e)
