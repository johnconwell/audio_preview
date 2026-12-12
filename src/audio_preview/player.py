"""Playback controller that wraps Qt Multimedia."""

from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer


class PlayerController(QObject):
    """Plays one audio file at a time.

    Keeps Qt Multimedia details out of the window code. Positions and
    durations are in milliseconds; volume is a percentage (0-100).
    """

    positionChanged = Signal(int)
    durationChanged = Signal(int)
    playbackStateChanged = Signal(QMediaPlayer.PlaybackState)
    mediaStatusChanged = Signal(QMediaPlayer.MediaStatus)
    error = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._audio_output = QAudioOutput(self)
        self._player = QMediaPlayer(self)
        self._player.setAudioOutput(self._audio_output)
        self._current: Path | None = None

        self._player.positionChanged.connect(self.positionChanged.emit)
        self._player.durationChanged.connect(self.durationChanged.emit)
        self._player.playbackStateChanged.connect(self.playbackStateChanged.emit)
        self._player.mediaStatusChanged.connect(self.mediaStatusChanged.emit)
        self._player.errorOccurred.connect(self._on_error)

    # ------------------------------------------------------------- properties
    @property
    def current_file(self) -> Path | None:
        return self._current

    @property
    def has_media(self) -> bool:
        return self._current is not None

    def playback_state(self) -> QMediaPlayer.PlaybackState:
        return self._player.playbackState()

    def position(self) -> int:
        return self._player.position()

    def duration(self) -> int:
        return self._player.duration()

    def volume(self) -> int:
        return round(self._audio_output.volume() * 100)

    # --------------------------------------------------------------- commands
    def load_and_play(self, path: str | Path) -> None:
        """Stop whatever is playing, load *path* and start playing it."""
        self._player.stop()
        self._current = Path(path)
        self._player.setSource(QUrl.fromLocalFile(str(self._current)))
        self._player.play()

    def play(self) -> None:
        if self.has_media:
            self._player.play()

    def pause(self) -> None:
        self._player.pause()

    def stop(self) -> None:
        self._player.stop()

    def seek(self, ms: int) -> None:
        self._player.setPosition(max(0, int(ms)))

    def set_volume(self, percent: int) -> None:
        percent = min(100, max(0, int(percent)))
        self._audio_output.setVolume(percent / 100)

    # ---------------------------------------------------------------- private
    def _on_error(self, error: QMediaPlayer.Error, _message: str) -> None:
        name = self._current.name if self._current else "this file"
        if error == QMediaPlayer.Error.FormatError:
            reason = "the file may be damaged or in an unsupported format"
        elif error == QMediaPlayer.Error.ResourceError:
            reason = "the file could not be opened"
        else:
            reason = "an unexpected playback error occurred"
        self.error.emit(f"Can't play {name}: {reason}.")
