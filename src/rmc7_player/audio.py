import pygame
from mutagen import File as MutagenFile


class Audio:
    """Small wrapper around pygame.mixer.music."""

    def __init__(self):
        pygame.mixer.init()
        self.stop()

    def stop(self):
        pygame.mixer.music.stop()
        self.playing = False
        self.paused = False
        self.duration = 0.0
        self.offset = 0.0

    def play(self, path: str) -> bool:
        self.stop()
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
        except pygame.error:
            return False

        try:
            metadata = MutagenFile(path)
            self.duration = float(metadata.info.length) if metadata else 0.0
        except Exception:
            self.duration = 0.0

        self.playing = True
        return True

    def toggle_pause(self) -> None:
        if not self.playing:
            return
        if self.paused:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()
        self.paused = not self.paused

    def position(self) -> float:
        if not self.playing:
            return 0.0
        position_ms = pygame.mixer.music.get_pos()
        return self.offset + max(position_ms, 0) / 1000.0

    def seek(self, seconds: float) -> bool:
        if not self.playing or not self.duration:
            return False
        seconds = min(max(float(seconds), 0.0), max(self.duration - 0.5, 0.0))
        try:
            pygame.mixer.music.play(start=seconds)
        except pygame.error:
            return False
        self.offset = seconds
        if self.paused:
            pygame.mixer.music.pause()
        return True

    def finished(self) -> bool:
        return self.playing and not self.paused and not pygame.mixer.music.get_busy()

    def set_volume(self, value: float) -> None:
        pygame.mixer.music.set_volume(min(max(float(value), 0.0), 1.0))
