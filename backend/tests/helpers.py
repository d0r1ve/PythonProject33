"""Общие фабрики тестовых изображений и данных для автотестов."""

from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image


def make_test_image(name: str = "dish.png", size: tuple[int, int] = (640, 640), color: tuple[int, int, int] = (180, 90, 50)) -> SimpleUploadedFile:
    """Создаёт валидное тестовое изображение с заданным разрешением."""
    buf = BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")
