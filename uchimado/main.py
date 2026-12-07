"""うち窓の起動

  uchimado                 ホーム画面から始める
  uchimado --mode=shiho    司法書士モードですぐ始める
  （もじ窓のボタンは basic / shiho / linux を使う）
"""

import argparse
import sys

from uchimado import APP_ID, APP_NAME, VERSION
from uchimado.core import lessons


def parse_args(argv):
    ap = argparse.ArgumentParser(prog=APP_ID, description=f"{APP_NAME}: タイピング練習ソフト")
    ap.add_argument("--mode", default="basic",
                    help="練習の種類: " + " / ".join(lessons.MODES))
    ap.add_argument("--version", action="version", version=f"{APP_ID} {VERSION}")
    return ap.parse_args(argv)


def run(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    mode = args.mode if args.mode in lessons.MODES else "basic"

    from PySide6.QtWidgets import QApplication
    from uchimado.app_window import AppWindow

    app = QApplication(sys.argv[:1])
    app.setApplicationName(APP_ID)
    app.setApplicationDisplayName(APP_NAME)
    app.setDesktopFileName(APP_ID)
    win = AppWindow(start_mode=mode)
    win.show()
    return app.exec()
