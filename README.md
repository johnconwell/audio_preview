# Audio Preview

Audio Preview is a small Windows app for quickly listening to a folder full of sound files. Pick a folder, and every MP3, WAV and OGG file inside it appears in a list, ready to play with a double-click.

It is handy for browsing sample packs, sound effects, voice recordings or music drafts without importing anything into a media library.

## Quick Start

Audio Preview runs on Windows. You don't need to type any commands.

### Run it

1. Install **Python 3.10 or newer** from [python.org](https://www.python.org/downloads/). During installation, tick **"Add Python to PATH"**.
2. Download this project (on GitHub, click **Code → Download ZIP**) and unzip it anywhere you like.
3. Open the unzipped folder and double-click **`run.bat`**.
   - The first time, a black window appears while Audio Preview sets itself up. This needs an internet connection and may take a minute or two. The window closes by itself when the app opens. Later launches are quick.
4. Open the **File** menu, click **Choose Folder...** and select a folder that contains audio files.
5. Double-click any file in the list to start listening.

### Make a standalone app (optional)

If you want a version of Audio Preview you can copy to another Windows computer without installing Python there:

1. Double-click **`build.bat`** and wait for it to finish. This can take a few minutes. When it says **Build finished**, press any key to close the window.
2. Open the new **`dist\Audio Preview`** folder and double-click **`Audio Preview.exe`**.
3. To use it on another computer, copy the whole **`Audio Preview`** folder, not just the `.exe` file.

## Features

- **Open a folder** – use **File > Choose Folder...** to pick any folder on your computer and its audio files are listed automatically.
- **Supported formats** – MP3, WAV and OGG files.
- **Double-click to play** – double-click a file in the list and it starts playing right away. Double-clicking another file switches to it.
- **Play and Pause** – select a file and click Play to hear it, or pause and pick up again exactly where you left off.
- **Seek bar** – shows how far through the file you are, along with the current time and total length. Drag the slider, or click anywhere along it, to jump to any second in the file.
- **Volume control** – a slider to make playback louder or quieter, with the level shown as a percentage.
- **Keyboard shortcuts** – press Enter to play the selected file and Space to pause or resume.
- **About** – see which version of Audio Preview you have.
- **Remembers your settings** – the last folder you opened and your volume level are restored next time you start the app.

## How to Use

### Choosing a folder

Open the **File** menu and click **Choose Folder...** (or press **Ctrl+O**), then browse to the folder that holds your sounds. Every MP3, WAV and OGG file in that folder is shown in the list. Other kinds of files are ignored. To look at a different folder, just choose **File > Choose Folder...** again.

### Playing a file

Double-click a file in the list. The file is highlighted and begins playing from the start.

You can also click a file once to select it and then click **Play**. Selecting a file doesn't interrupt what's already playing; the new file starts when you click **Play**.

If a file can't be played, a message appears at the bottom of the window.

When a file finishes, playback stops and the seek bar goes back to the start. Click **Play** to hear it again.

### Pausing and resuming

- Click **Pause** to stop playback without losing your place.
- Click **Play** to continue from where you paused. If you've selected a different file in the meantime, **Play** starts that file instead.

The Play and Pause buttons are greyed out until you've selected a file.

### Jumping to a different point

Drag the seek slider left or right and let go, or simply click the point you want. Playback continues from that point. The time display next to the slider shows the current position and the length of the file.

### Changing the volume

Drag the volume slider to the right to make it louder, or to the left to make it quieter. The volume starts at 80% the first time you use the app, and after that it remembers the level you left it at.

### Keyboard shortcuts

| Key | Action |
|-----|--------|
| Enter | Play the selected file |
| Space | Pause, or play (same as the Play button) |
| Ctrl+O | Choose a folder |
| Ctrl+Q | Close Audio Preview |
| Up / Down arrows | Move through the list |

### Finding the version

Open the **About** menu and click **About Audio Preview** to see the version number and a short description of the app.

## Troubleshooting

- **My files don't appear in the list.** Check that they end in `.mp3`, `.wav` or `.ogg`. Files in sub-folders are not shown; choose that sub-folder directly instead.
- **A file won't play.** The file may be damaged or saved in an unusual variant of the format. Try opening it in another player to check.
- **`run.bat` says Python was not found.** Install Python from python.org and make sure **"Add Python to PATH"** is ticked, then double-click `run.bat` again.
- **The first launch fails during setup.** Check your internet connection and double-click `run.bat` again.
- **`build.bat` says it could not remove the old dist folder.** Close Audio Preview if it's running from the `dist` folder, then try again.
- **I can't hear anything.** Check the app's volume slider as well as your computer's volume and output device.
