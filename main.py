from __future__ import annotations

import sys

from dotenv import load_dotenv
from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow
from utils.file_utils import ensure_temp_dir


def main() -> int:
    load_dotenv()
    ensure_temp_dir()

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
