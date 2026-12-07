"""Разрешение и установка иконки приложения."""

import ctypes
import tempfile
from pathlib import Path

from config import IconConfig
from paths import BUNDLE_DIR


def build_icon_from_emoji(icon_cfg: IconConfig) -> str | None:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None

    font_path = next((p for p in icon_cfg.font_paths if Path(p).exists()), None)
    if not font_path:
        return None

    size = icon_cfg.size
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype(font_path, int(size * 0.75))
    except OSError:
        return None

    try:
        bbox = draw.textbbox((0, 0), icon_cfg.emoji, font=font)
    except Exception:
        return None

    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text(((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1]),
              icon_cfg.emoji, font=font)

    out_path = Path(tempfile.gettempdir()) / "kolodec_emoji_icon.ico"
    try:
        img.save(out_path, sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                                   (64, 64), (128, 128), (256, 256)])
    except Exception:
        return None
    return str(out_path)


def resolve_icon(icon_cfg: IconConfig) -> str | None:
    candidate = BUNDLE_DIR / icon_cfg.subfolder / icon_cfg.file_name
    if candidate.exists():
        return str(candidate)
    return build_icon_from_emoji(icon_cfg)


def set_app_user_model_id(app_id: str) -> None:
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    except Exception:
        pass


def apply_icon_to_hwnd(icon_path, title, retries=10) -> bool:
    if not icon_path:
        return False
    try:
        user32 = ctypes.windll.user32
    except Exception:
        return False

    IMAGE_ICON = 1
    LR_LOADFROMFILE = 0x00000010
    LR_DEFAULTSIZE = 0x00000040
    WM_SETICON = 0x0080
    ICON_SMALL = 0
    ICON_BIG = 1

    hicon = user32.LoadImageW(
        None, icon_path, IMAGE_ICON, 0, 0,
        LR_LOADFROMFILE | LR_DEFAULTSIZE,
    )
    if not hicon:
        print(f"[ICON] LoadImageW failed for {icon_path}")
        return False

    hwnd = user32.FindWindowW(None, title)
    if not hwnd:
        if retries > 0:
            from kivy.clock import Clock
            Clock.schedule_once(
                lambda dt: apply_icon_to_hwnd(icon_path, title, retries - 1),
                0.2,
            )
        return False

    user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon)
    user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon)
    print(f"[ICON] WM_SETICON applied to HWND={hwnd}")
    return True