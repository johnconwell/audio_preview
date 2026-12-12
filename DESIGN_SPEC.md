# Audio Preview – Design Specification

## 1. Purpose

Audio Preview is a desktop application for auditioning audio files in a folder. This document holds the technical details of the program: requirements, chosen technology, architecture and the implementation plan.

## 2. Functional Requirements

| ID | Requirement |
|----|-------------|
| FR-1 | The user can select a folder through a native folder-picker dialog. |
| FR-2 | After selection, all files in that folder with extensions `.mp3`, `.wav` or `.ogg` (case-insensitive) are listed automatically. |
| FR-3 | Double-clicking a list entry loads that file and starts playback immediately, stopping any file that was playing. |
| FR-4 | A **Play** button resumes (or starts) playback of the current file. |
| FR-5 | A **Pause** button pauses playback while keeping the current position. |
| FR-6 | A seek slider shows the playback position, updates continuously while playing, and can be dragged to seek to any whole second of the file. |
| FR-7 | Current position and total duration are displayed (e.g. `01:23 / 03:45`). |
| FR-8 | A volume slider controls output volume (0–100 %). |

### Non-functional goals

- Primary target is Windows; the code itself stays cross-platform (macOS/Linux can run it from source).
- Starts quickly and lists folders of several hundred files without noticeable delay.
- Seeking is accurate to within about one second for all three formats, including variable-bitrate MP3.
- No command-line use is required to run or build the app: everything is driven by double-clicking `run.bat` and `build.bat`.

### Behaviour rules

- While the user drags the seek slider, position updates from the player must not move the slider. The seek is applied when the slider is released.
- When a track ends, playback stops and the slider returns to the start; **Play** restarts the track.
- Unreadable or corrupt files produce a non-fatal message in the status bar; the list remains usable.
- Only the top level of the chosen folder is scanned (no recursion). Entries are sorted case-insensitively by file name.
- Play/Pause are disabled until a file has been loaded.

## 3. Technology

| Concern | Choice |
|---------|--------|
| Language | Python 3.10 or newer |
| GUI toolkit | PySide6 (Qt 6, LGPL) – `QtWidgets` |
| Audio playback | Qt Multimedia: `QMediaPlayer` + `QAudioOutput` (FFmpeg backend in Qt 6.5+) |
| Packaging | PyInstaller (one-folder build) |
| Dependency isolation | A local virtual environment in `.venv/`, created automatically by the batch files |
| Launch / build | `run.bat` and `build.bat` (Windows batch files) |

PySide6 is pinned to a minimum of 6.5 so that the FFmpeg multimedia backend is the default on all platforms, giving consistent MP3/WAV/OGG decoding and accurate seeking.

## 4. Project Layout

```
audio_preview/
├── README.md               User documentation
├── DESIGN_SPEC.md          This document
├── requirements.txt        Runtime dependencies (PySide6)
├── requirements-dev.txt    Build dependencies (PyInstaller)
├── run.bat                 Sets up .venv if needed and launches the app
├── build.bat               Sets up .venv if needed and builds dist\Audio Preview\
├── audio_preview.spec      PyInstaller build configuration
├── src/
│   └── audio_preview/
│       ├── __init__.py
│       ├── __main__.py     Entry point: python -m audio_preview
│       ├── main_window.py  MainWindow: layout and signal wiring
│       ├── player.py       PlayerController: wraps QMediaPlayer/QAudioOutput
│       ├── file_scanner.py Folder scanning and extension filtering
│       └── time_format.py  Millisecond → "mm:ss" / "h:mm:ss" formatting
└── tests/
    ├── test_file_scanner.py
    └── test_time_format.py
```

## 5. Architecture

### 5.1 Components

- **`file_scanner.scan_folder(path) -> list[Path]`**: pure function, no Qt. Returns regular files in `path` whose lower-cased suffix is in `{".mp3", ".wav", ".ogg"}`, sorted by `name.casefold()`.
- **`time_format.format_ms(ms) -> str`**: pure function. Returns `mm:ss`, or `h:mm:ss` for durations of an hour or more. Negative/unknown values render as `00:00`.
- **`PlayerController(QObject)`**: owns one `QMediaPlayer` and one `QAudioOutput`. Exposes `load_and_play(path)`, `play()`, `pause()`, `seek(ms)`, `set_volume(percent)`, and re-emits `positionChanged`, `durationChanged`, `playbackStateChanged`, `mediaStatusChanged` and an `error(str)` signal. Keeps Qt Multimedia details out of the window code.
- **`MainWindow(QMainWindow)`**: builds the UI and connects widgets to the controller.

### 5.2 Window layout

```
┌───────────────────────────────────────────────┐
│ [Choose Folder]  C:\Sounds\Drums               │
├───────────────────────────────────────────────┤
│ kick_01.wav                                    │
│ snare_02.ogg                     (QListWidget) │
│ hat_loop.mp3                                   │
├───────────────────────────────────────────────┤
│ 00:42 ━━━━━━━━━●──────────────────── 02:15     │
│ [▶ Play] [❚❚ Pause]         Volume ━━━━●──     │
├───────────────────────────────────────────────┤
│ Status bar: now playing / errors               │
└───────────────────────────────────────────────┘
```

### 5.3 Signal wiring

| Source | Signal | Handler |
|--------|--------|---------|
| Choose Folder button | `clicked` | `QFileDialog.getExistingDirectory` → `scan_folder` → repopulate list; store full path in each item's `Qt.UserRole` |
| File list | `itemDoubleClicked` | `controller.load_and_play(item path)`; highlight item; show name in status bar |
| Play button | `clicked` | `controller.play()` |
| Pause button | `clicked` | `controller.pause()` |
| Seek slider | `sliderPressed` | set `_dragging = True` |
| Seek slider | `sliderMoved` | update time label preview only |
| Seek slider | `sliderReleased` | `controller.seek(value * 1000)`; `_dragging = False` |
| Volume slider (0–100) | `valueChanged` | `controller.set_volume(value)` → `QAudioOutput.setVolume(value / 100)` |
| Player | `durationChanged(ms)` | slider range `0 … ms // 1000`; update total-time label |
| Player | `positionChanged(ms)` | if not `_dragging`: slider value `ms // 1000`; update current-time label |
| Player | `mediaStatusChanged` | on `EndOfMedia`: stop and reset slider to 0 |
| Player | `error` | show message in status bar |

The seek slider works in whole seconds (FR-6); a click on the slider track should also jump to that position (handled by a small `QSlider` subclass or by applying `setValue` + seek on `actionTriggered`).

Default volume is 80 %.

## 6. Implementation Plan

Each step should leave the app in a runnable state and be committed separately.

1. **Project skeleton and dependencies**
   - Create the `src/audio_preview/` package with an empty `__init__.py` and a `__main__.py` that opens an empty `QMainWindow` titled "Audio Preview".
   - Add `requirements.txt` containing `PySide6>=6.5`, and `.gitignore` entries for `.venv/`, `build/`, `dist/` and `__pycache__/`.

2. **`run.bat` – one-click launcher**
   - Change to the batch file's own folder (`cd /d "%~dp0"`) so it works when double-clicked from Explorer.
   - Look for Python (`py -3` launcher first, then `python`). If not found, print a clear message telling the user to install Python 3.10+ from python.org with "Add Python to PATH" ticked, then `pause` and exit.
   - If `.venv\` does not exist, create it (`-m venv .venv`) and install `requirements.txt` into it, printing "First-time setup, this may take a minute…".
   - Reinstall requirements when `requirements.txt` is newer than a marker file (`.venv\installed.marker`), so dependency changes are picked up automatically.
   - Launch the app with `.venv\Scripts\pythonw.exe -m audio_preview` (with `src` on `PYTHONPATH`) so no console window stays open.
   - On any setup failure, keep the console open (`pause`) so the user can read the error.

3. **File scanning**
   - Implement `file_scanner.scan_folder` and unit tests covering: extension filtering, upper-case extensions (`.MP3`), ignoring sub-folders, sorting, empty folder, and a non-existent folder (returns empty list).

4. **Folder selection and file list (FR-1, FR-2)**
   - Add the Choose Folder button, folder path label and `QListWidget` to `MainWindow`.
   - Populate the list from `scan_folder`; show "No audio files found" in the status bar when empty.

5. **Playback controller and double-click to play (FR-3)**
   - Implement `PlayerController` around `QMediaPlayer` + `QAudioOutput`.
   - Wire `itemDoubleClicked` to `load_and_play`; surface player errors in the status bar.

6. **Play and Pause buttons (FR-4, FR-5)**
   - Add the buttons; enable them once a file is loaded.
   - Reflect state: disable Play while playing and Pause while paused/stopped.

7. **Seek slider and time display (FR-6, FR-7)**
   - Implement `time_format.format_ms` with unit tests (0, 59 s, 61 s, 1 h+, negative).
   - Add the slider and the two time labels; implement the drag-guard behaviour and end-of-media reset described in §5.3.

8. **Volume control (FR-8)**
   - Add the volume slider with default 80 %, wired to `QAudioOutput.setVolume`.

9. **Polish and manual test pass**
   - Keyboard support: Enter on a list item plays it; Space toggles play/pause.
   - Remember the last folder and volume between sessions using `QSettings`.
   - Manually test with MP3 (CBR and VBR), WAV (16-bit and 24-bit) and OGG Vorbis files, including seeking near the start and end of each, and a deliberately corrupt file.

10. **`build.bat` – one-click standalone build**
    - Add `requirements-dev.txt` containing `pyinstaller`.
    - Add `audio_preview.spec`: one-folder, windowed (no console) build named "Audio Preview", entry point `src/audio_preview/__main__.py`, collecting the PySide6 Qt Multimedia plugins and FFmpeg libraries.
    - `build.bat` reuses the same Python-detection and `.venv` setup logic as `run.bat` (shared via a small `scripts\setup_env.bat` called from both), installs `requirements-dev.txt`, deletes old `build\` and `dist\` folders, runs `pyinstaller audio_preview.spec --noconfirm`, and finishes with a message pointing to `dist\Audio Preview\Audio Preview.exe` before `pause`.
    - Verify the built `.exe` runs on a Windows machine without Python installed and plays all three formats.

11. **Documentation update**
    - Confirm the README's Quick Start and feature descriptions match the finished app (button names, default volume, keyboard shortcuts).
    - Update this document with any deviations made during implementation.

## 7. Testing

- **Automated:** `pytest` unit tests for `file_scanner` and `time_format` (pure Python, no audio device needed).
- **Manual:** the playback checklist in step 9, run from source via `run.bat` and again against the PyInstaller build from step 10.
