"""The main Audio Preview window."""

from pathlib import Path

from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QCloseEvent, QKeySequence, QShortcut
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QSlider,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from .file_scanner import scan_folder
from .player import PlayerController
from .seek_slider import SeekSlider
from .time_format import format_ms

PATH_ROLE = Qt.ItemDataRole.UserRole
DEFAULT_VOLUME = 80
SETTINGS_FOLDER = "last_folder"
SETTINGS_VOLUME = "volume"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Audio Preview")
        self.resize(640, 480)
        self._folder: Path | None = None
        self.player = PlayerController(self)

        # Folder row
        self.choose_folder_button = QPushButton("Choose Folder")
        self.folder_label = QLabel("No folder selected")
        self.folder_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        folder_row = QHBoxLayout()
        folder_row.addWidget(self.choose_folder_button)
        folder_row.addWidget(self.folder_label, 1)

        # File list
        self.file_list = QListWidget()

        # Seek row
        self.position_label = QLabel(format_ms(0))
        self.duration_label = QLabel(format_ms(0))
        self.seek_slider = SeekSlider()
        self.seek_slider.setRange(0, 0)
        self.seek_slider.setEnabled(False)
        seek_row = QHBoxLayout()
        seek_row.addWidget(self.position_label)
        seek_row.addWidget(self.seek_slider, 1)
        seek_row.addWidget(self.duration_label)
        self._dragging = False

        # Transport controls
        style = self.style()
        self.play_button = QPushButton(
            style.standardIcon(QStyle.StandardPixmap.SP_MediaPlay), "Play"
        )
        self.pause_button = QPushButton(
            style.standardIcon(QStyle.StandardPixmap.SP_MediaPause), "Pause"
        )
        controls_row = QHBoxLayout()
        controls_row.addWidget(self.play_button)
        controls_row.addWidget(self.pause_button)
        controls_row.addStretch(1)

        # Volume
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setFixedWidth(140)
        self.volume_slider.setToolTip("Volume")
        self.volume_value_label = QLabel()
        self.volume_value_label.setMinimumWidth(
            self.volume_value_label.fontMetrics().horizontalAdvance("100%")
        )
        controls_row.addWidget(QLabel("Volume"))
        controls_row.addWidget(self.volume_slider)
        controls_row.addWidget(self.volume_value_label)

        layout = QVBoxLayout()
        layout.addLayout(folder_row)
        layout.addWidget(self.file_list, 1)
        layout.addLayout(seek_row)
        layout.addLayout(controls_row)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.statusBar().showMessage("Choose a folder to get started.")

        self.choose_folder_button.clicked.connect(self.choose_folder)
        self.file_list.itemDoubleClicked.connect(self.play_item)
        self.play_button.clicked.connect(self.player.play)
        self.pause_button.clicked.connect(self.player.pause)
        self.player.playbackStateChanged.connect(self._update_buttons)
        self.player.error.connect(self.show_error)

        self.seek_slider.sliderPressed.connect(self._on_seek_pressed)
        self.seek_slider.sliderMoved.connect(self._on_seek_moved)
        self.seek_slider.sliderReleased.connect(self._on_seek_released)
        self.player.durationChanged.connect(self._on_duration_changed)
        self.player.positionChanged.connect(self._on_position_changed)
        self.player.mediaStatusChanged.connect(self._on_media_status_changed)

        self.volume_slider.valueChanged.connect(self._on_volume_changed)

        # Keyboard shortcuts
        for key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            shortcut = QShortcut(QKeySequence(key), self.file_list)
            shortcut.setContext(Qt.ShortcutContext.WidgetShortcut)
            shortcut.activated.connect(self.play_selected)
        space = QShortcut(QKeySequence(Qt.Key.Key_Space), self)
        space.activated.connect(self.toggle_play_pause)

        self._update_buttons()
        self._restore_settings()
        self.file_list.setFocus()

    # ----------------------------------------------------------------- folder
    def choose_folder(self) -> None:
        start = str(self._folder) if self._folder else ""
        folder = QFileDialog.getExistingDirectory(self, "Choose Folder", start)
        if folder:
            self.load_folder(folder)

    def load_folder(self, folder: str | Path) -> None:
        self._folder = Path(folder)
        self.folder_label.setText(str(self._folder))
        self.file_list.clear()
        files = scan_folder(self._folder)
        for path in files:
            item = QListWidgetItem(path.name)
            item.setData(PATH_ROLE, str(path))
            item.setToolTip(str(path))
            self.file_list.addItem(item)
        if files:
            count = len(files)
            self.statusBar().showMessage(
                f"{count} audio file{'s' if count != 1 else ''} found."
            )
        else:
            self.statusBar().showMessage("No audio files found in this folder.")

    # --------------------------------------------------------------- playback
    def play_item(self, item: QListWidgetItem) -> None:
        path = Path(item.data(PATH_ROLE))
        self.file_list.setCurrentItem(item)
        self.player.load_and_play(path)
        self._update_buttons()
        self.statusBar().showMessage(f"Playing {path.name}")

    def play_selected(self) -> None:
        item = self.file_list.currentItem()
        if item is not None:
            self.play_item(item)

    def toggle_play_pause(self) -> None:
        if self.player.playback_state() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        elif self.player.has_media:
            self.player.play()
        else:
            self.play_selected()

    def show_error(self, message: str) -> None:
        self.statusBar().showMessage(message)

    def _update_buttons(self, *_args) -> None:
        playing = (
            self.player.playback_state() == QMediaPlayer.PlaybackState.PlayingState
        )
        has_media = self.player.has_media
        self.play_button.setEnabled(has_media and not playing)
        self.pause_button.setEnabled(has_media and playing)

    # ------------------------------------------------------------------- seek
    def _on_duration_changed(self, ms: int) -> None:
        self.seek_slider.setRange(0, max(0, ms // 1000))
        self.seek_slider.setEnabled(ms > 0)
        self.duration_label.setText(format_ms(ms))

    def _on_position_changed(self, ms: int) -> None:
        if self._dragging:
            return
        self.seek_slider.setValue(ms // 1000)
        self.position_label.setText(format_ms(ms))

    def _on_seek_pressed(self) -> None:
        self._dragging = True

    def _on_seek_moved(self, seconds: int) -> None:
        self.position_label.setText(format_ms(seconds * 1000))

    def _on_seek_released(self) -> None:
        self.player.seek(self.seek_slider.value() * 1000)
        self._dragging = False

    def _on_media_status_changed(self, status: QMediaPlayer.MediaStatus) -> None:
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.player.stop()
            self.seek_slider.setValue(0)
            self.position_label.setText(format_ms(0))
        elif status in (
            QMediaPlayer.MediaStatus.NoMedia,
            QMediaPlayer.MediaStatus.InvalidMedia,
        ):
            self._on_duration_changed(0)
            self._on_position_changed(0)

    # ----------------------------------------------------------------- volume
    def _on_volume_changed(self, percent: int) -> None:
        self.player.set_volume(percent)
        self.volume_value_label.setText(f"{percent}%")

    # --------------------------------------------------------------- settings
    def _settings(self) -> QSettings:
        return QSettings()

    def _restore_settings(self) -> None:
        settings = self._settings()
        volume = settings.value(SETTINGS_VOLUME, DEFAULT_VOLUME, type=int)
        self.volume_slider.setValue(volume)
        self._on_volume_changed(self.volume_slider.value())
        folder = settings.value(SETTINGS_FOLDER, "", type=str)
        if folder and Path(folder).is_dir():
            self.load_folder(folder)

    def _save_settings(self) -> None:
        settings = self._settings()
        settings.setValue(SETTINGS_VOLUME, self.volume_slider.value())
        if self._folder is not None:
            settings.setValue(SETTINGS_FOLDER, str(self._folder))

    def closeEvent(self, event: QCloseEvent) -> None:
        self._save_settings()
        self.player.stop()
        super().closeEvent(event)
