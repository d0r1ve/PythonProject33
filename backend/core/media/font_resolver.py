"""Поиск TrueType-шрифта с поддержкой кириллицы для водяных знаков."""

from pathlib import Path
from django.conf import settings
from PIL import ImageFont

LOCAL_FONTS_DIR = Path(__file__).resolve().parent / "fonts"

CANDIDATE_FONTS = [
    str(LOCAL_FONTS_DIR / "DejaVuSans-Bold.ttf"),
    str(LOCAL_FONTS_DIR / "DejaVuSans.ttf"),
    str(LOCAL_FONTS_DIR / "NotoSans-Regular.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/tahoma.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
]


def _collect_local_font_files() -> list[str]:
    """Собирает дополнительные TTF/OTF-шрифты из локальной папки core/media/fonts/."""
    if not LOCAL_FONTS_DIR.is_dir():
        return []
    found = sorted(
        str(p)
        for p in LOCAL_FONTS_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".ttf", ".otf"}
    )
    return found


def load_cyrillic_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Загружает кириллический шрифт указанного размера с надёжным fallback."""
    custom = getattr(settings, "WATERMARK_FONT_PATH", "")
    search_paths = (
        ([custom] if custom else []) + CANDIDATE_FONTS + _collect_local_font_files()
    )
    for path_str in dict.fromkeys(search_paths):
        if path_str and Path(path_str).is_file():
            try:
                return ImageFont.truetype(path_str, size=size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()
