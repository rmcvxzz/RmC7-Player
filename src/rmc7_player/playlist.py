import os
import random
from pathlib import Path
from typing import Optional

from .config import SUPPORTED_EXTENSIONS


class Playlist:
    """Track list and playback order."""

    def __init__(self, rng: Optional[random.Random] = None):
        self.tracks: list[str] = []
        self.history: list[int] = []
        self.current = 0
        self.shuffle = False
        self._rng = rng or random

    def load(self, folder: os.PathLike[str] | str) -> list[str]:
        folder_path = Path(folder)
        files = sorted(folder_path.iterdir(), key=lambda path: path.name.lower())
        self.tracks = [
            str(path)
            for path in files
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
        ]
        self.history.clear()
        self.current = 0
        return self.tracks

    def select(self, index: int) -> None:
        if not self.tracks:
            raise IndexError("cannot select a track from an empty playlist")
        index = index % len(self.tracks)
        if index != self.current:
            self.history.append(self.current)
        self.current = index

    def next_index(self) -> int:
        count = len(self.tracks)
        if count == 0:
            return 0
        if self.shuffle and count > 1:
            choices = [index for index in range(count) if index != self.current]
            return self._rng.choice(choices)
        return (self.current + 1) % count

    def back(self) -> int:
        if not self.tracks:
            return 0
        if self.shuffle and self.history:
            self.current = self.history.pop()
        else:
            self.current = (self.current - 1) % len(self.tracks)
        return self.current
