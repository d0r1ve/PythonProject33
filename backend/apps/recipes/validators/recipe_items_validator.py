"""Серверная валидация списков ингредиентов и шагов приготовления рецепта."""

from decimal import Decimal, InvalidOperation
from typing import Any
from apps.recipes.models.taxonomy import ALLOWED_UNITS, Ingredient


def parse_positive_int(raw: Any) -> int | None:
    """Преобразует значение в положительное целое или возвращает None."""
    try:
        val = int(str(raw).strip())
        return val if val > 0 else None
    except (ValueError, TypeError):
        return None


def _parse_quantity(raw: Any) -> Decimal:
    """Преобразует количество ингредиента в Decimal или возвращает 0."""
    try:
        return Decimal(str(raw or "").replace(",", "."))
    except InvalidOperation:
        return Decimal("0")


def validate_steps_payload(
    steps: list[dict[str, Any]],
    errors: dict[str, list[str]],
) -> list[dict[str, Any]]:
    """Валидирует наличие минимум 1 шага и длину полей каждого шага."""
    if not steps:
        errors.setdefault("steps", []).append("Добавьте хотя бы один шаг приготовления.")
        return []
    cleaned: list[dict[str, Any]] = []
    for idx, step in enumerate(steps):
        title = str(step.get("title") or "").strip()
        desc = str(step.get("description") or "").strip()
        if not title:
            errors.setdefault(f"steps.{idx}.title", []).append("Заголовок шага обязателен.")
        elif len(title) > 40:
            errors.setdefault(f"steps.{idx}.title", []).append("Заголовок шага до 40 символов.")
        if not desc:
            errors.setdefault(f"steps.{idx}.description", []).append(
                "Описание шага обязательно."
            )
        elif len(desc) > 255:
            errors.setdefault(f"steps.{idx}.description", []).append(
                "Описание шага до 255 символов."
            )
        cleaned.append({"title": title, "description": desc, "order": idx + 1})
    return cleaned


def validate_ingredients_payload(
    items: list[dict[str, Any]],
    errors: dict[str, list[str]],
) -> list[dict[str, Any]]:
    """Валидирует наличие минимум 1 ингредиента, количество > 0 и единицы."""
    if not items:
        errors.setdefault("ingredients", []).append("Добавьте хотя бы один ингредиент.")
        return []
    cleaned: list[dict[str, Any]] = []
    seen_ids: set[int] = set()
    for idx, item in enumerate(items):
        ing_id = parse_positive_int(item.get("id") or item.get("ingredient_id"))
        ingredient = Ingredient.objects.filter(id=ing_id).first() if ing_id else None
        row_valid = True
        if not ingredient:
            errors.setdefault(f"ingredients.{idx}.id", []).append(
                "Выберите существующий ингредиент."
            )
            row_valid = False
        elif ing_id in seen_ids:
            errors.setdefault(f"ingredients.{idx}.id", []).append(
                "Дубликат ингредиента в рецепте."
            )
            row_valid = False
        elif ing_id is not None:
            seen_ids.add(ing_id)

        qty = _parse_quantity(item.get("quantity"))
        if qty <= 0:
            errors.setdefault(f"ingredients.{idx}.quantity", []).append("Количество должно быть > 0.")
        raw_unit = item.get("unit") or (ingredient.unit if ingredient else "")
        unit = str(raw_unit).strip()
        if unit not in ALLOWED_UNITS:
            errors.setdefault(f"ingredients.{idx}.unit", []).append("Недопустимая единица измерения.")
        if row_valid and ing_id is not None:
            cleaned.append({"ingredient_id": ing_id, "quantity": qty, "unit": unit})
    return cleaned
