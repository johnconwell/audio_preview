# Audio Preview – Design Specification

## 1. Purpose

Audio Preview is a desktop application for auditioning audio files in a folder. This document holds the technical details of the program. At this stage it describes the functional requirements and compares candidate technology stacks; the chosen stack, architecture and implementation details will be added once a stack is selected.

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

- Runs on Windows, macOS and Linux.
- Starts quickly and lists folders of several hundred files without noticeable delay.
- Seeking is accurate to within about one second for all three formats, including variable-bitrate MP3.
- Simple to build and to distribute to non-technical users.

### Behaviour notes common to every stack

- While the user drags the seek slider, position updates from the player must not move the slider (avoid "fighting" the user). The seek is applied on release, or throttled during the drag.
- When a track ends, playback stops, the slider returns to the start (or stays at the end) and the Play button restarts the track.
- Unreadable or corrupt files produce a non-fatal error message; the list remains usable.
- The initial version scans only the top level of the chosen folder (no recursion).

## 3. Candidate Technology Stacks

### 3.1 Python + PySide6 / PyQt6 (Qt Multimedia)

Qt widgets for the UI (`QListWidget`, `QSlider`, `QPushButton`, `QFileDialog`) and `QMediaPlayer` + `QAudioOutput` for playback.

**Pros**
- Very little code: Qt provides the list, sliders, folder dialog and a media player with position/duration signals out of the box.
- Native-looking UI on all three platforms.
- Python is quick to write and easy to read.
- Qt 6 Multimedia uses an FFmpeg backend, giving consistent MP3/WAV/OGG support across platforms.

**Cons**
- Distribution is heavy: packaging with PyInstaller or Nuitka yields 60–150 MB bundles, and macOS code signing/notarisation of such bundles is fiddly.
- PyQt6 is GPL/commercial; PySide6 (LGPL) avoids that but must be chosen deliberately.
- Codec availability can still vary with the Qt build and platform backend.

### 3.2 Electron (HTML/CSS/JavaScript, Node.js)

A Chromium window running a web UI; playback through the HTML5 `<audio>` element; folder selection via `dialog.showOpenDialog` and file listing via Node `fs`.

**Pros**
- HTML5 audio natively handles MP3, WAV and OGG in Chromium on all platforms, with built-in `currentTime`, `duration` and `volume`.
- Huge ecosystem and easy, flexible styling.
- Mature packaging and auto-update tooling (electron-builder, Electron Forge).

**Cons**
- Large footprint: ~100–200 MB installers and high memory use for a very small app.
- Requires care with security settings (context isolation, preload scripts, local file URLs).
- Two-process model (main/renderer with IPC) adds boilerplate for something this simple.

### 3.3 Tauri (Rust backend + web frontend)

A web UI rendered in the operating system's own WebView, with a small Rust core for the folder dialog and file listing. Playback either in the WebView's `<audio>` element or natively in Rust (e.g. the `rodio` crate with `symphonia` decoders).

**Pros**
- Small binaries (a few MB) and low memory use.
- Web UI flexibility with a native, secure backend.
- Rust playback via `rodio`/`symphonia` gives identical format support everywhere.

**Cons**
- System WebViews differ: WebKitGTK on Linux and WKWebView on macOS have historically had gaps with OGG Vorbis in `<audio>`, so native Rust playback is likely needed — which means implementing position, seek and volume logic yourself.
- Requires both Rust and JavaScript toolchains; Rust has a steeper learning curve.
- Seeking in compressed formats through `rodio` is less mature than in browser or Qt players.

### 3.4 C# / .NET (Avalonia UI + LibVLCSharp or NAudio)

Avalonia for a cross-platform XAML UI; LibVLCSharp (cross-platform) or NAudio (Windows-only) for playback.

**Pros**
- Strong typing, good tooling, and a clean MVVM structure that suits the slider/time-binding logic.
- LibVLC plays essentially every audio format and handles seeking robustly.
- Single-file, self-contained publishing is built in to .NET.

**Cons**
- LibVLC native libraries add ~40–80 MB and must be shipped per platform.
- NAudio's OGG support needs an extra package and is Windows-only, so it rules out cross-platform use.
- Avalonia is less widely known than WPF; WPF itself is Windows-only.

### 3.5 Python + Tkinter + pygame / python-vlc

The standard-library Tkinter UI with a separate audio library.

**Pros**
- Tkinter ships with Python; no extra GUI dependency.
- Very approachable for beginners.

**Cons**
- `pygame.mixer.music` cannot report track duration and has inconsistent seeking across formats (seeking within WAV is unsupported in some versions), making FR-6/FR-7 hard to meet; `mutagen` would be needed for durations.
- `python-vlc` fixes playback but requires VLC to be installed on the user's machine or bundled.
- Tkinter looks dated and requires manual work for a polished UI.

### 3.6 Browser-only web app (no install)

A static web page using the File System Access API (`showDirectoryPicker`) or `<input type="file" webkitdirectory>` plus HTML5 `<audio>`.

**Pros**
- Nothing to install; launch by opening a URL or a local HTML file.
- Smallest codebase of all options; trivially cross-platform.

**Cons**
- `showDirectoryPicker` works only in Chromium-based browsers; the `webkitdirectory` fallback re-reads the whole folder each time and shows a browser upload prompt.
- Safari does not play OGG Vorbis in `<audio>`.
- Feels like a web page rather than a desktop app; no native file associations.

## 4. Comparison Summary

| Stack | Format support (MP3/WAV/OGG) | Effort | Bundle size | Cross-platform | Native feel |
|-------|------------------------------|--------|-------------|----------------|-------------|
| Python + PySide6 | Good (FFmpeg backend) | Low | Large | Yes | Good |
| Electron | Excellent | Low–Medium | Very large | Yes | Fair |
| Tauri | Varies by WebView; good with Rust audio | Medium–High | Very small | Yes | Fair–Good |
| .NET + Avalonia + LibVLC | Excellent | Medium | Large | Yes | Good |
| Python + Tkinter + pygame/VLC | Partial / external dependency | Low | Medium | Yes | Poor |
| Browser-only | Good except OGG on Safari | Very low | None | Browser-dependent | Poor |

## 5. Next Steps

1. Choose a stack. Python + PySide6 and Electron are the lowest-effort options that meet every requirement; Tauri is the best choice if small download size is a priority.
2. Extend this document with the architecture, module layout, UI wireframe, playback state machine and build/packaging instructions for the chosen stack.
3. Update the Quick Start in `README.md` to match the actual release artifacts.
