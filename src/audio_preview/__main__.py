"""Entry point: ``python -m audio_preview``."""

import sys

from PySide6.QtWidgets import QApplication

from audio_preview import __version__
from audio_preview.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setOrganizationName("AudioPreview")
    app.setApplicationName("Audio Preview")
    app.setApplicationVersion(__version__)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
