"""Find the audio files in a folder."""

from pathlib import Path

AUDIO_EXTENSIONS = frozenset({".mp3", ".wav", ".ogg"})


def is_audio_file(path: Path) -> bool:
    """Return True if *path* has a supported audio extension (any case)."""
    return path.suffix.lower() in AUDIO_EXTENSIONS


def scan_folder(folder: str | Path) -> list[Path]:
    """Return the supported audio files directly inside *folder*.

    Sub-folders are not searched. The result is sorted by file name,
    ignoring case. A folder that does not exist or cannot be read gives an
    empty list.
    """
    folder = Path(folder)
    try:
        entries = list(folder.iterdir())
    except OSError:
        return []
    files = [p for p in entries if is_audio_file(p) and p.is_file()]
    return sorted(files, key=lambda p: p.name.casefold())
