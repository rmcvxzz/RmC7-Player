import sys
import types

import pytest


class FakeMusic:
    def __init__(self):
        self.busy = False
        self.position = 0
        self.paused = False
        self.volume = 1.0
        self.loaded = None
        self.start_calls = []

    def stop(self):
        self.busy = False
        self.paused = False

    def load(self, path):
        self.loaded = path

    def play(self, start=None):
        self.busy = True
        self.start_calls.append(start)

    def pause(self):
        self.paused = True

    def unpause(self):
        self.paused = False

    def get_pos(self):
        return self.position

    def get_busy(self):
        return self.busy

    def set_volume(self, volume):
        self.volume = volume


class FakeMixer:
    def __init__(self):
        self.music = FakeMusic()

    def init(self):
        pass


@pytest.fixture
def fake_audio(monkeypatch):
    pygame = types.ModuleType("pygame")
    pygame.mixer = FakeMixer()
    pygame.error = RuntimeError
    monkeypatch.setitem(sys.modules, "pygame", pygame)

    mutagen = types.ModuleType("mutagen")
    mutagen.File = lambda path: types.SimpleNamespace(
        info=types.SimpleNamespace(length=125.0)
    )
    monkeypatch.setitem(sys.modules, "mutagen", mutagen)

    sys.modules.pop("rmc7_player.audio", None)
    from rmc7_player.audio import Audio

    return Audio(), pygame


def test_play_loads_track_and_reads_duration(fake_audio):
    audio, pygame = fake_audio
    assert audio.play("song.mp3")
    assert audio.playing
    assert audio.duration == 125.0
    assert pygame.mixer.music.loaded == "song.mp3"


def test_pause_and_position(fake_audio):
    audio, pygame = fake_audio
    audio.play("song.mp3")
    pygame.mixer.music.position = 2500
    audio.toggle_pause()

    assert audio.paused
    assert audio.position() == 2.5


def test_seek_clamps_to_track_bounds(fake_audio):
    audio, pygame = fake_audio
    audio.play("song.mp3")

    assert audio.seek(999)
    assert audio.offset == 124.5
    assert pygame.mixer.music.start_calls[-1] == 124.5


def test_volume_is_clamped(fake_audio):
    audio, pygame = fake_audio
    audio.set_volume(2)
    assert pygame.mixer.music.volume == 1.0
