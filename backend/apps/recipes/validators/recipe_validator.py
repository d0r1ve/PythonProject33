"""Серверная валидация основных полей рецепта и фасад валидаторов состава."""

from decimal import Decimal, InvalidOperation
from typing import Any
from apps.recipes.models.recipe import Recipe
from apps.recipes.models.taxonomy import Category
from apps.recipes.validators.recipe_items_validator import (
    parse_positive_int,
    validate_ingredients_payload,
    validate_steps_payload,
)

VALID_DIFFICULTIES = {
    Recipe.DIFFICULTY_EASY,
    Recipe.DIFFICULTY_MEDIUM,
    Recipe.DIFFICULTY_HARD,
}


def validate_recipe_fields(
    payload: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, list[str]]]:
    """Проверяет базовые поля рецепта и возвращает очищенные значения + ошибки."""
    errors: dict[str, list[str]] = {}
    title = str(payload.get("title") or "").strip()
    desc = str(payload.get("description") or "").strip()
    if not title or len(title) > 20:
        errors.setdefault("title", []).append("Название обязательно (от 1 до 20 символов).")
    if len(desc) < 50 or len(desc) > 250:
        errors.setdefault("description", []).append("Описание должно содержать от 50 до 250 символов.")
    cooking_time = parse_positive_int(payload.get("cooking_time"))
    if cooking_time is None:
        errors.setdefault("cooking_time", []).append("Время приготовления должно быть > 0 минут.")
    difficulty = str(payload.get("difficulty") or "").strip()
    if difficulty not in VALID_DIFFICULTIES:
        errors.setdefault("difficulty", []).append("Выберите сложность: легко, средне или сложно.")
    price = _parse_price(payload.get("price"), errors)
    cat_id = parse_positive_int(payload.get("category_id"))
    if cat_id is None or not Category.objects.filter(id=cat_id).exists():
        errors.setdefault("category_id", []).append("Выберите существующую категорию.")
    cleaned = {
        "title": title,
        "description": desc,
        "cooking_time": cooking_time,
        "difficulty": difficulty,
        "price": price,
        "category_id": cat_id,
    }
    return cleaned, errors


def _parse_price(raw: Any, errors: dict[str, list[str]]) -> Decimal:
    """Проверяет цену: пусто/0 (бесплатно) или строго > 100."""
    text = str(raw if raw is not None else "").strip()
    if not text:
        return Decimal("0.00")
    try:
        val = Decimal(text.replace(",", "."))
    except InvalidOperation:
        errors.setdefault("price", []).append("Укажите корректную числовую стоимость.")
        return Decimal("0.00")
    if val < 0:
        errors.setdefault("price", []).append("Цена не может быть отрицательной.")
        return Decimal("0.00")
    if val == Decimal("0"):
        return Decimal("0.00")
    if val <= Decimal("100"):
        errors.setdefault("price", []).append("Цена платного рецепта должна быть строго больше 100.")
    return val


__all__ = [
    "VALID_DIFFICULTIES",
    "validate_ingredients_payload",
    "validate_recipe_fields",
    "validate_steps_payload",
]
