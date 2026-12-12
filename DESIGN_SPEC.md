# Audio Preview – Design Specification

## 1. Purpose

Audio Preview is a desktop application for auditioning audio files in a folder. Current version: **0.1.0**. This document holds the technical details of the program: requirements, chosen technology, architecture and the implementation plan.

## 2. Functional Requirements

| ID | Requirement |
|----|-------------|
| FR-1 | The user can select a folder through a native folder-picker dialog, opened from **File > Choose Folder...** (Ctrl+O). |
| FR-2 | After selection, all files in that folder with extensions `.mp3`, `.wav` or `.ogg` (case-insensitive) are listed automatically. |
| FR-3 | Double-clicking a list entry loads that file and starts playback immediately, stopping any file that was playing. |
| FR-4 | A **Play** button plays the file selected in the list. If the selected file is the one already loaded, it resumes from the paused position; if a different file is selected (e.g. by a single click), that file is loaded and played from the start. |
| FR-5 | A **Pause** button pauses playback while keeping the current position. |
| FR-6 | A seek slider shows the playback position, updates continuously while playing, and can be dragged to seek to any whole second of the file. |
| FR-7 | Current position and total duration are displayed (e.g. `01:23 / 03:45`). |
| FR-8 | A volume slider controls output volume (0–100 %). |
| FR-9 | A menu bar has a **File** menu (Choose Folder..., Exit) and an **About** menu whose "About Audio Preview" item shows application information: name, version, description, supported formats, and Python/PySide6/Qt versions. |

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
- Single-clicking a list item only selects it; it does not interrupt the file that is playing.
- Play is enabled when the selected file differs from the loaded file, or when the loaded file is paused/stopped. Pause is enabled only while playing.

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
├── .gitattributes          Keeps CRLF line endings in .bat files
├── run.bat                 Sets up .venv if needed and launches the app
├── build.bat               Sets up .venv if needed and builds dist\Audio Preview\
├── audio_preview.spec      PyInstaller build configuration
├── scripts/
│   └── setup_env.bat       Shared: find Python, create .venv, install requirements
├── src/
│   └── audio_preview/
│       ├── __init__.py
│       ├── __main__.py     Entry point: python -m audio_preview
│       ├── main_window.py  MainWindow: layout and signal wiring
│       ├── player.py       PlayerController: wraps QMediaPlayer/QAudioOutput
│       ├── seek_slider.py  SeekSlider: QSlider that jumps to the clicked point
│       ├── file_scanner.py Folder scanning and extension filtering
│       └── time_format.py  Millisecond → "mm:ss" / "h:mm:ss" formatting
└── tests/
    ├── conftest.py         Puts src/ on the import path
    ├── test_file_scanner.py
    └── test_time_format.py
```

## 5. Architecture

### 5.1 Components

- **`file_scanner.scan_folder(path) -> list[Path]`**: pure function, no Qt. Returns regular files in `path` whose lower-cased suffix is in `{".mp3", ".wav", ".ogg"}`, sorted by `name.casefold()`.
- **`time_format.format_ms(ms) -> str`**: pure function. Returns `mm:ss`, or `h:mm:ss` for durations of an hour or more. Negative/unknown values render as `00:00`.
- **`PlayerController(QObject)`**: owns one `QMediaPlayer` and one `QAudioOutput`. Exposes `load_and_play(path)`, `play()`, `pause()`, `seek(ms)`, `set_volume(percent)`, and re-emits `positionChanged`, `durationChanged`, `playbackStateChanged`, `mediaStatusChanged` and an `error(str)` signal. Keeps Qt Multimedia details out of the window code.
- **`PlayerController` errors**: `QMediaPlayer.errorOccurred` is translated into a short, user-friendly message (`FormatError` → "may be damaged or in an unsupported format", `ResourceError` → "could not be opened").
- **`SeekSlider(QSlider)`**: handles left-button press/move/release itself. A press moves the handle straight to the clicked point and starts a drag (`setSliderDown(True)` → `sliderPressed`); moves call `setSliderPosition` (→ `sliderMoved`); release ends the drag (→ `sliderReleased`). This avoids relying on the handle being under the cursor after a jump, which fails for short files where the value rounds to a whole second far from the click.
- **`MainWindow(QMainWindow)`**: builds the menu bar and UI, connects widgets to the controller, handles keyboard shortcuts and saves/restores settings.

### 5.2 Window layout

```
┌───────────────────────────────────────────────┐
│ File  About                          (menu bar) │
├───────────────────────────────────────────────┤
│ Folder:  C:\Sounds\Drums                       │
├───────────────────────────────────────────────┤
│ kick_01.wav                                    │
│ snare_02.ogg                     (QListWidget) │
│ hat_loop.mp3                                   │
├───────────────────────────────────────────────┤
│ 00:42 ━━━━━━━━━●──────────────────── 02:15     │
│ [▶ Play] [❚❚ Pause]    Volume ━━━━●──  80%     │
├───────────────────────────────────────────────┤
│ Status bar: now playing / errors               │
└───────────────────────────────────────────────┘
```

### 5.3 Signal wiring

| Source | Signal | Handler |
|--------|--------|---------|
| File > Choose Folder... (Ctrl+O) | `triggered` | `QFileDialog.getExistingDirectory` → `scan_folder` → repopulate list; store full path in each item's `Qt.UserRole` |
| File > Exit (Ctrl+Q) | `triggered` | `close()` |
| About > About Audio Preview | `triggered` | `QMessageBox.about` with name, `__version__`, description, formats, Python/PySide6/Qt versions |
| File list | `currentItemChanged` | update Play/Pause enabled state |
| File list | `itemDoubleClicked` | `controller.load_and_play(item path)`; highlight item; show name in status bar |
| Play button | `clicked` | `MainWindow.play()`: if the selected file differs from `controller.current_file`, `load_and_play(selected)`; otherwise `controller.play()` (resume) |
| Pause button | `clicked` | `controller.pause()` |
| Seek slider | `sliderPressed` | set `_dragging = True` |
| Seek slider | `sliderMoved` | update time label preview only |
| Seek slider | `sliderReleased` | `controller.seek(value * 1000)`; `_dragging = False` |
| Volume slider (0–100) | `valueChanged` | `controller.set_volume(value)` → `QAudioOutput.setVolume(value / 100)`; update percentage label |
| Player | `durationChanged(ms)` | slider range `0 … ms // 1000`; update total-time label |
| Player | `positionChanged(ms)` | if not `_dragging`: slider value `ms // 1000`; update current-time label |
| Player | `mediaStatusChanged` | on `EndOfMedia`: stop and reset slider to 0; on `NoMedia`/`InvalidMedia`: reset slider and labels |
| Player | `playbackStateChanged` | enable/disable Play and Pause |
| Enter / Return (file list focused) | `QShortcut.activated` | play the selected item |
| Space (anywhere in window) | `QShortcut.activated` | pause if playing; otherwise same as the Play button |
| Window | `closeEvent` | save settings, stop playback |
| Player | `error` | show message in status bar |

The seek slider works in whole seconds (FR-6); a click anywhere on the track jumps to that position (see `SeekSlider`).

Default volume is 80 %.

### 5.4 Version

The version is defined once, as `__version__` in `src/audio_preview/__init__.py` (currently `0.1.0`). It is passed to `QApplication.setApplicationVersion` and shown in the About dialog.

### 5.5 Settings

Stored with `QSettings` (organization "AudioPreview", application "Audio Preview"; on Windows this is the registry under `HKEY_CURRENT_USER\Software\AudioPreview\Audio Preview`).

| Key | Meaning | Default |
|-----|---------|---------|
| `last_folder` | Folder loaded at startup, if it still exists | none |
| `volume` | Volume slider value, 0–100 | 80 |

### 5.6 Batch files

- `scripts\setup_env.bat` is called by both `run.bat` and `build.bat` with one or more requirements files. It looks for Python 3.10+ via `py -3`, then `python` (a version check also rejects the Microsoft Store `python` placeholder), creates `.venv` if `.venv\Scripts\python.exe` is missing, and installs each requirements file.
- Change detection: after a successful install, the requirements file is copied to `.venv\<name>.installed`. On later runs `fc /b` compares the two; any difference triggers a reinstall. (Content comparison was used instead of the timestamp comparison originally planned because batch files cannot compare file times reliably.)
- `run.bat` launches the app with `start "" .venv\Scripts\pythonw.exe -m audio_preview` (with `PYTHONPATH=src`) so the console window closes immediately; on failure it stays open with `pause`.
- `build.bat` deletes `build\` and `dist\`, runs `python -m PyInstaller audio_preview.spec --noconfirm --clean`, checks that `dist\Audio Preview\Audio Preview.exe` exists, and always ends with `pause` so the result can be read.
- Batch files are stored in Git with CRLF line endings and marked `-text` in `.gitattributes`, so they keep CRLF in clones and in GitHub ZIP downloads.

## 6. Implementation Plan

Each step should leave the app in a runnable state and be committed separately.

**Status:** steps 1–12 are implemented. Outstanding: running `run.bat` and `build.bat` on a real Windows machine and testing the built `.exe` on a PC without Python (step 10). Development so far was verified on Linux (see §7).

1. **Project skeleton and dependencies**
   - Create the `src/audio_preview/` package with an empty `__init__.py` and a `__main__.py` that opens an empty `QMainWindow` titled "Audio Preview".
   - Add `requirements.txt` containing `PySide6>=6.5`, and `.gitignore` entries for `.venv/`, `build/`, `dist/` and `__pycache__/`.

2. **`run.bat` – one-click launcher**
   - Change to the batch file's own folder (`cd /d "%~dp0"`) so it works when double-clicked from Explorer.
   - Look for Python (`py -3` launcher first, then `python`). If not found, print a clear message telling the user to install Python 3.10+ from python.org with "Add Python to PATH" ticked, then `pause` and exit.
   - If `.venv\` does not exist, create it (`-m venv .venv`) and install `requirements.txt` into it, printing "First-time setup, this may take a minute…".
   - Reinstall requirements when `requirements.txt` has changed since the last install, so dependency changes are picked up automatically (implemented as a content comparison, see §5.6).
   - The Python detection and `.venv` setup live in `scripts\setup_env.bat` from this step on, so `build.bat` can reuse them.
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
    - `build.bat` reuses the same Python-detection and `.venv` setup logic as `run.bat` (`scripts\setup_env.bat`, added in step 2), installs `requirements-dev.txt`, deletes old `build\` and `dist\` folders, runs `pyinstaller audio_preview.spec --noconfirm`, and finishes with a message pointing to `dist\Audio Preview\Audio Preview.exe` before `pause`.
    - Verify the built `.exe` runs on a Windows machine without Python installed and plays all three formats.

11. **Documentation update**
    - Confirm the README's Quick Start and feature descriptions match the finished app (button names, default volume, keyboard shortcuts).
    - Update this document with any deviations made during implementation.

12. **Menu bar, About dialog and play-selected behaviour (version 0.1.0)**
    - Add a **File** menu with Choose Folder... (Ctrl+O) and Exit (Ctrl+Q); remove the Choose Folder button.
    - Add an **About** menu with "About Audio Preview", showing the information listed in FR-9.
    - Make Play (and Space) play the selected file when it differs from the loaded one (FR-4); keep Play enabled in that case even while another file is playing.
    - Set the version to 0.1.0 and show it in the About dialog.

## 7. Testing

- **Automated:** `pytest` unit tests for `file_scanner` and `time_format` (pure Python, no audio device needed). Run with `.venv\Scripts\python -m pip install pytest` once, then `.venv\Scripts\python -m pytest`.
- **Manual:** the playback checklist in step 9, run from source via `run.bat` and again against the PyInstaller build from step 10.

### Verification done so far (Linux, PySide6 6.12, Qt offscreen platform)

- All three formats load, report the correct duration and play: MP3 (CBR and VBR), WAV (16-bit and 24-bit) and OGG Vorbis.
- Clicking at 75 % of the seek bar lands on the expected second for every format, including a 6-second file.
- During a drag the slider and time label are not moved by playback; the seek is applied on release.
- At the end of a track playback stops, the slider resets to 0, and Play restarts the track.
- A corrupt `.mp3` shows "Can't play corrupt.mp3: the file may be damaged or in an unsupported format." and the list remains usable.
- Enter, Space, Up/Down work as documented, including Space while a button has focus.
- Menus contain the expected items and shortcuts; the About dialog shows version 0.1.0.
- Single-click a different file then Play plays the new file, whether the old one was playing, paused or nothing was loaded; Play on the same paused file resumes; Space behaves the same as Play.
- Last folder and volume are restored on the next start.
- `audio_preview.spec` builds a working one-folder app with PyInstaller 6, including Qt's FFmpeg libraries.

Not yet verified: the batch files themselves and the Windows build, which need a Windows machine.
