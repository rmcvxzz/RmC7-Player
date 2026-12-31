import json

from rmc7_player.config import Settings, load_config, save_config


def test_load_config_missing_file(tmp_path):
    assert load_config(tmp_path / "missing.json") == Settings()


def test_save_and_load_config(tmp_path):
    path = tmp_path / "config.json"

    assert save_config("/music", 0.42, path)
    assert load_config(path) == Settings(folder="/music", volume=0.42)


def test_load_config_clamps_volume_and_rejects_bad_folder(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"folder": 123, "volume": 9}), encoding="utf-8")

    assert load_config(path) == Settings(folder=None, volume=1.0)


def test_load_config_handles_malformed_json(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("{not json", encoding="utf-8")

    assert load_config(path) == Settings()
