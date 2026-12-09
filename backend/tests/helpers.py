"""Общие фабрики тестовых изображений и данных рецепта для автотестов."""

from io import BytesIO
import json
from typing import Any
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image


def make_test_image(
    name: str = "dish.png",
    size: tuple[int, int] = (640, 640),
    color: tuple[int, int, int] = (180, 90, 50),
) -> SimpleUploadedFile:
    """Создаёт валидное тестовое изображение с заданным разрешением."""
    buf = BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


def build_recipe_multipart_payload(
    title: str,
    category_id: int,
    ingredients: list[dict[str, Any]],
    steps: list[dict[str, str]],
    images: list[SimpleUploadedFile] | None = None,
    delete_image_ids: list[int] | None = None,
    default_image_choice: str = "new:0",
    price: str = "250",
) -> dict[str, Any]:
    """Формирует словарь полей и файлов для multipart/form-data запроса рецепта."""
    payload: dict[str, Any] = {
        "title": title,
        "description": (
            "Насыщенное домашнее блюдо по традиционному рецепту "
            "с ароматными специями и подачей."
        ),
        "cooking_time": "80",
        "difficulty": "средне",
        "price": price,
        "category_id": str(category_id),
        "ingredients": json.dumps(ingredients),
        "steps": json.dumps(steps),
        "default_image_choice": default_image_choice,
    }
    if delete_image_ids is not None:
        payload["delete_image_ids"] = json.dumps(delete_image_ids)
    if images:
        payload["images[]"] = images
    return payload
