from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Optional


SUPPORTED_EXTENSIONS = (".mp3", ".wav", ".ogg", ".flac")
SUPPORTED = SUPPORTED_EXTENSIONS
CONFIG_PATH = Path(os.path.expanduser("~")) / ".rmc7-player.json"
CONFIG = str(CONFIG_PATH)
ACCENT = "#1f538d"
MUTED = "#2b2b2b"


@dataclass(frozen=True)
class Settings:
    folder: Optional[str] = None
    volume: float = 0.7


def load_config(path: Optional[os.PathLike[str] | str] = None) -> Settings:
    config_path = Path(path) if path is not None else CONFIG_PATH
    try:
        with config_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        volume = float(data.get("volume", 0.7))
        volume = min(max(volume, 0.0), 1.0)
        folder = data.get("folder")
        return Settings(folder if isinstance(folder, str) else None, volume)
    except (OSError, ValueError, TypeError, AttributeError, json.JSONDecodeError):
        return Settings()


def save_config(
    folder: Optional[str],
    volume: float,
    path: Optional[os.PathLike[str] | str] = None,
) -> bool:
    config_path = Path(path) if path is not None else CONFIG_PATH
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        volume = min(max(float(volume), 0.0), 1.0)
        with config_path.open("w", encoding="utf-8") as file:
            json.dump({"folder": folder, "volume": volume}, file)
        return True
    except (OSError, ValueError, TypeError):
        return False
