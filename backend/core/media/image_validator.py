"""Валидация загружаемых изображений рецепта по формату, весу и размерам."""

from io import BytesIO
from pathlib import Path
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_BYTES = 2 * 1024 * 1024
MIN_WIDTH = 500
MIN_HEIGHT = 500


def validate_uploaded_image(uploaded: UploadedFile) -> bytes:
    """Проверяет расширение, размер <= 2 МБ, формат и разрешение >= 500x500."""
    ext = Path(uploaded.name or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Допустимы только изображения jpg, jpeg, png, webp.")
    raw = uploaded.read()
    uploaded.seek(0)
    if len(raw) == 0 or len(raw) > MAX_IMAGE_BYTES:
        raise ValueError("Размер каждого изображения не должен превышать 2 МБ.")
    try:
        probe = Image.open(BytesIO(raw))
        img_format = (probe.format or "").upper()
        probe.verify()
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise ValueError("Повреждённый или некорректный файл изображения.") from exc
    if img_format not in ALLOWED_FORMATS:
        raise ValueError("Формат содержимого должен быть JPG, PNG или WebP.")
    with Image.open(BytesIO(raw)) as img:
        oriented = ImageOps.exif_transpose(img)
        if oriented.width < MIN_WIDTH or oriented.height < MIN_HEIGHT:
            raise ValueError("Минимальное разрешение изображения — 500x500 пикселей.")
    return raw
