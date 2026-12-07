"""Конфигурация приложения."""

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List

from paths import APP_DIR
from version import APP_ID, APP_TITLE

CONFIG_FILE = APP_DIR / "config.json"


@dataclass
class WindowConfig:
    width: int = 1100
    height: int = 720
    min_width: int = 1000
    min_height: int = 600
    title: str = APP_TITLE


@dataclass
class IconConfig:
    emoji: str = "💧"
    subfolder: str = "ico"
    file_name: str = "kolodec.ico"
    size: int = 256
    font_paths: List[str] = field(default_factory=lambda: [
        r"C:\Windows\Fonts\seguiemj.ttf",
        r"C:\Windows\Fonts\segoeuiemoji.ttf",
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
        "/System/Library/Fonts/Apple Color Emoji.ttc",
    ])


@dataclass
class DataConfig:
    file_name: str = "readings.json"
    custom_path: str = ""  # Если пусто, используется локальный файл


@dataclass
class AppConfig:
    app_id: str = APP_ID
    window: WindowConfig = field(default_factory=WindowConfig)
    icon: IconConfig = field(default_factory=IconConfig)
    data: DataConfig = field(default_factory=DataConfig)

    @classmethod
    def load(cls, path: Path = CONFIG_FILE) -> "AppConfig":
        cfg = cls()
        if path.exists():
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                return cfg
            cfg = _merge(cfg, raw)
        return cfg

    def save(self, path: Path = CONFIG_FILE) -> None:
        """Сохраняет текущую конфигурацию в файл."""
        data = {
            "app_id": self.app_id,
            "window": asdict(self.window),
            "icon": asdict(self.icon),
            "data": asdict(self.data),
        }
        try:
            path.write_text(
                json.dumps(data, ensure_ascii=False, indent=4),
                encoding="utf-8",
            )
        except Exception as e:
            print(f"[CONFIG] Ошибка сохранения настроек: {e}")


def _merge(cfg: AppConfig, raw: dict) -> AppConfig:
    if "app_id" in raw:
        cfg.app_id = str(raw["app_id"])
    for section_name in ("window", "icon", "data"):
        section_raw = raw.get(section_name)
        if not isinstance(section_raw, dict):
            continue
        section = getattr(cfg, section_name)
        for key, value in section_raw.items():
            if hasattr(section, key):
                setattr(section, key, value)
    return cfg