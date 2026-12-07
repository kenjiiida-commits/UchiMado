"""うち窓のメインの窓。ホーム・練習・結果・記録の4つの画面を切り替える"""

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import QMainWindow, QStackedWidget

from uchimado import APP_NAME, VERSION
from uchimado.core import lessons, mojimado_link, records, settings
from uchimado.screens.home_screen import HomeScreen
from uchimado.screens.practice_screen import PracticeScreen
from uchimado.screens.record_screen import RecordScreen
from uchimado.screens.result_screen import ResultScreen

STYLE = """
QWidget { font-size: 14px; color: #2d3a4a; }
QMainWindow, QStackedWidget > QWidget { background: #fbf8f2; }
QLabel#appTitle { font-size: 26px; font-weight: bold; color: #3b5b8c; }
QLabel#stageTitle { font-size: 18px; font-weight: bold; color: #3b5b8c; }
QLabel#note, QLabel#hint { color: #888; font-size: 13px; }
QLabel#section { font-size: 15px; font-weight: bold; color: #555; margin-top: 6px; }
QLabel#today { font-size: 14px; color: #555; padding: 6px; }
QLabel#liveStats { font-size: 15px; padding-right: 10px; }
QFrame#problemCard { background: white; border: 1px solid #e3ddd0; border-radius: 14px; }
QLabel#display { font-size: 38px; font-weight: bold; padding-top: 6px; }
QLabel#kana { font-size: 22px; }
QLabel#romaji { font-size: 24px; font-family: monospace; padding-bottom: 6px; }
QLabel#meaning { background: #fff7dc; border: 1px solid #f0dc9a; border-radius: 10px;
                 padding: 8px 12px; font-size: 15px; }
QLabel#finger { font-size: 16px; }
QLabel#bigStars { font-size: 44px; color: #f2a900; }
QLabel#praise { font-size: 18px; }
QLabel#numbers { font-size: 16px; }
QLabel#weak { font-size: 16px; }
QFrame#banner { background: #fff0e0; border: 1px solid #f5c08a; border-radius: 10px; }
QPushButton { padding: 7px 16px; border-radius: 8px; border: 1px solid #c9c2b4; background: white; }
QPushButton:hover { background: #f3efe6; }
QPushButton#primary { background: #4a90d9; color: white; border: none; font-weight: bold; }
QPushButton#stageCard, QPushButton#specialCard {
    text-align: left; padding: 10px 16px; font-size: 14px; border-radius: 12px;
    border: 1px solid #dcd4c4; background: white; }
QPushButton#stageCard:hover { background: #eef5ff; border-color: #4a90d9; }
QPushButton#specialCard { background: #fff7dc; border-color: #f0dc9a; }
QPushButton#specialCard:hover { background: #ffefb8; }
"""


class AppWindow(QMainWindow):
    def __init__(self, start_mode="basic"):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME}（UchiMado） v{VERSION}")
        self.setWindowIcon(QIcon.fromTheme("uchimado"))
        self.resize(1040, 800)
        self.setStyleSheet(STYLE)
        self.settings = settings.load()
        self.data = records.load()
        self.layout_name, self.layout_source = self._resolve_layout()

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.home = HomeScreen()
        self.practice = PracticeScreen()
        self.result = ResultScreen()
        self.record = RecordScreen()
        for w in (self.home, self.practice, self.result, self.record):
            self.stack.addWidget(w)

        self.home.start_stage.connect(self.start_stage)
        self.home.show_records.connect(self.show_records)
        self.home.layout_changed.connect(self.change_layout)
        self.home.open_mojimado.connect(self.open_mojimado)
        self.practice.back.connect(self.show_home)
        self.practice.finished.connect(self.show_result)
        self.result.again.connect(self.start_stage)
        self.result.next_stage.connect(self.next_stage)
        self.result.home.connect(self.show_home)
        self.record.back.connect(self.show_home)

        if start_mode in lessons.ALL:
            self.start_stage(start_mode)
        else:
            self.show_home()

    def _resolve_layout(self):
        lay = self.settings.get("layout", "auto")
        if lay in ("jp", "us"):
            return lay, "手で選択"
        return mojimado_link.detect_layout()

    # --- 画面の切り替え ---
    def show_home(self):
        self.home.refresh(self.data, self.settings.get("layout", "auto"), self.layout_name,
                          self.layout_source, mojimado_link.japanese_ready(),
                          mojimado_link.mojimado_installed())
        self.stack.setCurrentWidget(self.home)

    def start_stage(self, sid):
        self.stack.setCurrentWidget(self.practice)
        self.practice.start(sid, self.layout_name)
        self.practice.setFocus()

    def next_stage(self, sid):
        ids = [s.sid for s in lessons.STAGES]
        if sid in ids and ids.index(sid) + 1 < len(ids):
            self.start_stage(ids[ids.index(sid) + 1])

    def show_result(self, res):
        records.add_session(self.data, res)
        records.save(self.data)
        self.result.show_result(res, self.layout_name)
        self.stack.setCurrentWidget(self.result)
        self.result.setFocus()

    def show_records(self):
        self.record.refresh(self.data, self.layout_name)
        self.stack.setCurrentWidget(self.record)
        self.record.setFocus()

    def change_layout(self, value):
        self.settings["layout"] = value
        settings.save(self.settings)
        self.layout_name, self.layout_source = self._resolve_layout()
        self.show_home()

    def open_mojimado(self):
        if not mojimado_link.launch_mojimado():
            QDesktopServices.openUrl(QUrl(mojimado_link.MOJIMADO_URL))
