"""JSON-сериализация списков и детальных карточек рецептов."""

from typing import Any
from django.conf import settings
from apps.recipes.models.recipe import Recipe
from core.formatting.time_formatter import format_cooking_time


def _media_url(rel_path: str | None) -> str | None:
    """Формирует публичный путь к медиафайлу."""
    if not rel_path:
        return None
    clean = rel_path.lstrip("/")
    return f"{settings.MEDIA_URL}{clean}"


def serialize_recipe_card(
    recipe: Recipe,
    favorite_ids: set[int] | None = None,
    purchased_ids: set[int] | None = None,
) -> dict[str, Any]:
    """Сериализует элемент списка рецептов с миниатюрой и formatted_time."""
    images = list(recipe.images.all())
    default_img = next((img for img in images if img.is_default), images[0] if images else None)
    thumb_path = default_img.thumbnail if default_img else recipe.image_path
    return {
        "id": recipe.id,
        "title": recipe.title,
        "description": recipe.description,
        "cooking_time": recipe.cooking_time,
        "formatted_time": format_cooking_time(recipe.cooking_time),
        "difficulty": recipe.difficulty,
        "price": str(recipe.price),
        "category": {"id": recipe.category.id, "name": recipe.category.name},
        "default_image": _media_url(thumb_path),
        "created_at": recipe.created_at.isoformat(),
        "user_id": recipe.user_id,
        "is_favorite": recipe.id in (favorite_ids or set()),
        "is_purchased": recipe.id in (purchased_ids or set()),
    }


def serialize_recipe_detail(
    recipe: Recipe,
    is_favorite: bool,
    is_purchased: bool,
) -> dict[str, Any]:
    """Сериализует полную карточку рецепта с галереей, ингредиентами и шагами."""
    images = [
        {
            "id": img.id,
            "url": _media_url(img.path),
            "thumbnail": _media_url(img.thumbnail),
            "is_default": img.is_default,
        }
        for img in recipe.images.all()
    ]
    ingredients = [
        {
            "id": link.ingredient_id,
            "title": link.ingredient.title,
            "quantity": float(link.quantity),
            "unit": link.unit,
        }
        for link in recipe.recipe_ingredients.select_related("ingredient").all()
    ]
    steps = [
        {
            "id": step.id,
            "title": step.title,
            "description": step.description,
            "order": step.order,
        }
        for step in recipe.steps.all().order_by("order", "id")
    ]
    base = serialize_recipe_card(
        recipe,
        {recipe.id} if is_favorite else set(),
        {recipe.id} if is_purchased else set(),
    )
    base["images"] = images
    base["ingredients"] = ingredients
    base["steps"] = steps
    return base
