"""Поиск TrueType-шрифта с поддержкой кириллицы для водяных знаков."""

from pathlib import Path
from django.conf import settings
from PIL import ImageFont

CANDIDATE_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def load_cyrillic_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Загружает кириллический шрифт указанного размера с надёжным fallback."""
    custom = getattr(settings, "WATERMARK_FONT_PATH", "")
    search_paths = ([custom] if custom else []) + CANDIDATE_FONTS
    for path_str in search_paths:
        if path_str and Path(path_str).is_file():
            try:
                return ImageFont.truetype(path_str, size=size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()
