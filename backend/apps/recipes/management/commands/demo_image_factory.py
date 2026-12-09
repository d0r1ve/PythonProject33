"""Генератор валидных PNG-изображений 640x640 для команды seed_demo."""

from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image, ImageDraw


def make_demo_image(
    filename: str,
    bg_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
) -> SimpleUploadedFile:
    """Генерирует валидное PNG-изображение 640x640 с композицией блюда."""
    img = Image.new("RGB", (640, 640), bg_rgb)
    draw = ImageDraw.Draw(img)
    draw.ellipse(
        (110, 110, 530, 530),
        fill=(255, 255, 255),
        outline=(216, 216, 222),
        width=6,
    )
    draw.ellipse((165, 165, 475, 475), fill=accent_rgb)
    draw.ellipse((230, 230, 410, 410), fill=bg_rgb)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return SimpleUploadedFile(filename, buf.getvalue(), content_type="image/png")
