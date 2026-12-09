"""Валидация категорий и ингредиентов перед сохранением."""

from apps.recipes.models.taxonomy import ALLOWED_UNITS, Category, Ingredient


def validate_category_name(name: str, exclude_id: int | None = None) -> dict[str, list[str]]:
    """Проверяет обязательность, длину <= 40 и уникальность названия категории."""
    errors: dict[str, list[str]] = {}
    cleaned = name.strip()
    if not cleaned:
        errors.setdefault("name", []).append("Название категории обязательно.")
        return errors
    if len(cleaned) > 40:
        errors.setdefault("name", []).append("Название категории не должно превышать 40 символов.")
    qs = Category.objects.filter(name__iexact=cleaned)
    if exclude_id is not None:
        qs = qs.exclude(id=exclude_id)
    if qs.exists():
        errors.setdefault("name", []).append("Категория с таким названием уже существует.")
    return errors


def validate_ingredient_data(
    title: str,
    unit: str,
    exclude_id: int | None = None,
) -> dict[str, list[str]]:
    """Проверяет название ингредиента (<= 20, уникальное) и единицу измерения."""
    errors: dict[str, list[str]] = {}
    cleaned = title.strip()
    if not cleaned:
        errors.setdefault("title", []).append("Название ингредиента обязательно.")
    elif len(cleaned) > 20:
        errors.setdefault("title", []).append("Максимум 20 символов в названии ингредиента.")
    else:
        qs = Ingredient.objects.filter(title__iexact=cleaned)
        if exclude_id is not None:
            qs = qs.exclude(id=exclude_id)
        if qs.exists():
            errors.setdefault("title", []).append("Ингредиент с таким названием уже существует.")
    if unit not in ALLOWED_UNITS:
        errors.setdefault("unit", []).append("Недопустимая единица измерения.")
    return errors
