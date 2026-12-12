"""Entry point: ``python -m audio_preview``."""

import sys

from PySide6.QtWidgets import QApplication, QMainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Audio Preview")
    window = QMainWindow()
    window.setWindowTitle("Audio Preview")
    window.resize(640, 480)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
