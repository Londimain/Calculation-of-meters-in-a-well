"""Определение путей: данные рядом с .exe, ресурсы в bundle."""

import sys
from pathlib import Path


def app_dir() -> Path:
    """Папка для пользовательских данных (рядом с .exe или скриптом)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def bundle_dir() -> Path:
    """Папка с ресурсами (в onefile — _MEIPASS)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


APP_DIR = app_dir()
BUNDLE_DIR = bundle_dir()