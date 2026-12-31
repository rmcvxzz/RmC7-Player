import random

import pytest

from rmc7_player.playlist import Playlist


def create_music_folder(tmp_path):
    (tmp_path / "z.ogg").write_text("ogg")
    (tmp_path / "A.MP3").write_text("mp3")
    (tmp_path / "track.flac").write_text("flac")
    (tmp_path / "track.wav").write_text("wav")
    (tmp_path / "cover.jpg").write_text("jpg")
    (tmp_path / "notes.txt").write_text("text")
    return tmp_path


def test_load_is_sorted_and_filters_supported_files(tmp_path):
    playlist = Playlist()

    tracks = playlist.load(create_music_folder(tmp_path))

    assert [track.rsplit("/", 1)[-1] for track in tracks] == [
        "A.MP3",
        "track.flac",
        "track.wav",
        "z.ogg",
    ]
    assert playlist.current == 0


def test_load_missing_folder_raises_os_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        Playlist().load(tmp_path / "missing")


def test_select_records_history_and_wraps_indices(tmp_path):
    playlist = Playlist()
    playlist.load(create_music_folder(tmp_path))

    playlist.select(2)
    playlist.select(99)

    assert playlist.current == 3
    assert playlist.history == [0, 2]


def test_shuffle_uses_only_alternative_tracks():
    playlist = Playlist(rng=random.Random(7))
    playlist.tracks = ["a", "b", "c"]
    playlist.current = 1
    playlist.shuffle = True

    assert playlist.next_index() in (0, 2)


def test_back_uses_shuffle_history_and_wraps_normally():
    playlist = Playlist()
    playlist.tracks = ["a", "b", "c"]
    playlist.current = 0
    assert playlist.back() == 2

    playlist.shuffle = True
    playlist.history = [1]
    assert playlist.back() == 1
