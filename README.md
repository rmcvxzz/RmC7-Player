# RmC7-Player

A small desktop music player built with Python, CustomTkinter, pygame, and Mutagen.

## Features

- Load folders containing MP3, WAV, OGG, or FLAC tracks
- Search the loaded playlist
- Play, pause, skip, seek, shuffle, repeat, and control volume
- Keyboard controls
- Restore the previous folder and volume

## Run

```bash
python -m pip install -r requirements.txt
python src/main.py
```

## Test

```bash
python -m pytest
```

## Build on Windows

Run `build.bat`, or run:

```bat
py -m PyInstaller --noconfirm RmC7-Player.spec
```

The executable is written to `dist/RmC7-Player/`.
