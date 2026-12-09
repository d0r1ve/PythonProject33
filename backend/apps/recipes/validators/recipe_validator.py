"""Серверная валидация полей рецепта, ингредиентов и шагов."""

from decimal import Decimal, InvalidOperation
from typing import Any
from apps.recipes.models.recipe import Recipe
from apps.recipes.models.taxonomy import ALLOWED_UNITS, Category, Ingredient

VALID_DIFFICULTIES = {Recipe.DIFFICULTY_EASY, Recipe.DIFFICULTY_MEDIUM, Recipe.DIFFICULTY_HARD}


def validate_recipe_fields(payload: dict[str, Any]) -> tuple[dict[str, Any], dict[str, list[str]]]:
    """Проверяет базовые поля рецепта и возвращает очищенные значения + ошибки."""
    errors: dict[str, list[str]] = {}
    title = str(payload.get("title") or "").strip()
    desc = str(payload.get("description") or "").strip()
    if not title or len(title) > 20:
        errors.setdefault("title", []).append("Название обязательно (от 1 до 20 символов).")
    if len(desc) < 50 or len(desc) > 250:
        errors.setdefault("description", []).append("Описание должно содержать от 50 до 250 символов.")
    cooking_time = _parse_positive_int(payload.get("cooking_time"))
    if cooking_time is None:
        errors.setdefault("cooking_time", []).append("Время приготовления должно быть > 0 минут.")
    difficulty = str(payload.get("difficulty") or "").strip()
    if difficulty not in VALID_DIFFICULTIES:
        errors.setdefault("difficulty", []).append("Выберите сложность: легко, средне или сложно.")
    price = _parse_price(payload.get("price"), errors)
    cat_id = _parse_positive_int(payload.get("category_id"))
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


def validate_steps_payload(steps: list[dict[str, Any]], errors: dict[str, list[str]]) -> list[dict[str, Any]]:
    """Валидирует каждый шаг (title <= 40, description <= 255)."""
    cleaned: list[dict[str, Any]] = []
    for idx, step in enumerate(steps):
        title = str(step.get("title") or "").strip()
        desc = str(step.get("description") or "").strip()
        if not title:
            errors.setdefault(f"steps.{idx}.title", []).append("Заголовок шага обязателен.")
        elif len(title) > 40:
            errors.setdefault(f"steps.{idx}.title", []).append("Заголовок шага до 40 символов.")
        if not desc:
            errors.setdefault(f"steps.{idx}.description", []).append("Описание шага обязательно.")
        elif len(desc) > 255:
            errors.setdefault(f"steps.{idx}.description", []).append("Описание шага до 255 символов.")
        cleaned.append({"title": title, "description": desc, "order": idx + 1})
    return cleaned


def validate_ingredients_payload(items: list[dict[str, Any]], errors: dict[str, list[str]]) -> list[dict[str, Any]]:
    """Валидирует список ингредиентов рецепта, количество > 0 и единицы измерения."""
    cleaned: list[dict[str, Any]] = []
    seen_ids: set[int] = set()
    for idx, item in enumerate(items):
        ing_id = _parse_positive_int(item.get("id") or item.get("ingredient_id"))
        ingredient = Ingredient.objects.filter(id=ing_id).first() if ing_id else None
        if not ingredient:
            errors.setdefault(f"ingredients.{idx}.id", []).append("Выберите существующий ингредиент.")
            continue
        if ing_id in seen_ids:
            errors.setdefault(f"ingredients.{idx}.id", []).append("Дубликат ингредиента в рецепте.")
            continue
        seen_ids.add(ing_id)
        try:
            qty = Decimal(str(item.get("quantity") or "").replace(",", "."))
        except InvalidOperation:
            qty = Decimal("0")
        if qty <= 0:
            errors.setdefault(f"ingredients.{idx}.quantity", []).append("Количество должно быть > 0.")
        unit = str(item.get("unit") or ingredient.unit).strip()
        if unit not in ALLOWED_UNITS:
            errors.setdefault(f"ingredients.{idx}.unit", []).append("Недопустимая единица измерения.")
        cleaned.append({"ingredient_id": ing_id, "quantity": qty, "unit": unit})
    return cleaned


def _parse_positive_int(raw: Any) -> int | None:
    """Преобразует значение в положительное целое или возвращает None."""
    try:
        val = int(str(raw).strip())
        return val if val > 0 else None
    except (ValueError, TypeError):
        return None


def _parse_price(raw: Any, errors: dict[str, list[str]]) -> Decimal:
    """Проверяет цену: пусто/0 (бесплатно) или строго > 100."""
    text = str(raw if raw is not None else "").strip()
    if text in {"", "0", "0.0", "0.00"}:
        return Decimal("0.00")
    try:
        val = Decimal(text.replace(",", "."))
    except InvalidOperation:
        errors.setdefault("price", []).append("Укажите корректную числовую стоимость.")
        return Decimal("0.00")
    if val <= Decimal("100"):
        errors.setdefault("price", []).append("Цена платного рецепта должна быть строго больше 100.")
    return val
