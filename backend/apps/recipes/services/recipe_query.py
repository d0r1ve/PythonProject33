"""Сервис фильтрации, сортировки и выборки рецептов для API и админки."""

from decimal import Decimal, InvalidOperation
from typing import Any
from django.db.models import Count, Q, QuerySet
from apps.recipes.models.recipe import Recipe

SORT_MAP = {
    "newest_desc": ("-created_at", "-id"),
    "newest_asc": ("created_at", "id"),
    "time_asc": ("cooking_time", "id"),
    "time_desc": ("-cooking_time", "-id"),
}


class RecipeQueryService:
    """Строит отфильтрованные и отсортированные QuerySet рецептов."""

    @classmethod
    def filter_recipes(
        cls,
        params: dict[str, Any],
        include_deleted: bool = False,
        ingredient_ids: list[int] | None = None,
        owner_id: int | None = None,
    ) -> QuerySet[Recipe]:
        """Применяет фильтры сложности, времени, категории, цены, ингредиентов и сортировку."""
        qs = Recipe.objects.select_related("category", "user").prefetch_related("images")
        if not include_deleted:
            qs = qs.filter(deleted_at__isnull=True)
        if owner_id is not None:
            qs = qs.filter(user_id=owner_id)
        qs = cls._apply_basic_filters(qs, params)
        qs = cls._apply_time_filters(qs, params)
        qs = cls._apply_price_filters(qs, params)
        if ingredient_ids:
            unique_ids = list(dict.fromkeys(ingredient_ids))
            qs = qs.annotate(
                matched_ing=Count(
                    "recipe_ingredients",
                    filter=Q(recipe_ingredients__ingredient_id__in=unique_ids),
                    distinct=True,
                )
            ).filter(matched_ing=len(unique_ids))
        sort_key = str(params.get("sort") or "newest_desc")
        order_fields = SORT_MAP.get(sort_key, SORT_MAP["newest_desc"])
        return qs.order_by(*order_fields)

    @staticmethod
    def _apply_basic_filters(qs: QuerySet[Recipe], params: dict[str, Any]) -> QuerySet[Recipe]:
        """Фильтрует по категории и уровню сложности."""
        cat_id = str(params.get("category_id") or "").strip()
        if cat_id.isdigit():
            qs = qs.filter(category_id=int(cat_id))
        difficulty = str(params.get("difficulty") or "").strip()
        if difficulty in {Recipe.DIFFICULTY_EASY, Recipe.DIFFICULTY_MEDIUM, Recipe.DIFFICULTY_HARD}:
            qs = qs.filter(difficulty=difficulty)
        return qs

    @staticmethod
    def _apply_time_filters(qs: QuerySet[Recipe], params: dict[str, Any]) -> QuerySet[Recipe]:
        """Фильтрует по диапазону time_range или явным time_min/time_max."""
        time_range = str(params.get("time_range") or "").strip()
        if time_range == "under_15":
            qs = qs.filter(cooking_time__lte=15)
        elif time_range == "60_120":
            qs = qs.filter(cooking_time__gte=60, cooking_time__lte=120)
        elif time_range == "over_120":
            qs = qs.filter(cooking_time__gt=120)
        time_min = str(params.get("time_min") or "").strip()
        time_max = str(params.get("time_max") or "").strip()
        if time_min.isdigit():
            qs = qs.filter(cooking_time__gte=int(time_min))
        if time_max.isdigit():
            qs = qs.filter(cooking_time__lte=int(time_max))
        return qs

    @staticmethod
    def _apply_price_filters(qs: QuerySet[Recipe], params: dict[str, Any]) -> QuerySet[Recipe]:
        """Фильтрует по минимальной и максимальной стоимости."""
        zero_is_unlimited = bool(params.get("zero_price_unlimited"))
        price_min = _to_decimal(params.get("price_min"))
        price_max = _to_decimal(params.get("price_max"))
        if price_min is not None:
            qs = qs.filter(price__gte=price_min)
        if price_max is not None:
            if not (zero_is_unlimited and price_max == 0):
                qs = qs.filter(price__lte=price_max)
        return qs


def _to_decimal(val: Any) -> Decimal | None:
    """Безопасно преобразует параметр цены в Decimal."""
    text = str(val if val is not None else "").strip()
    if not text:
        return None
    try:
        return Decimal(text.replace(",", "."))
    except InvalidOperation:
        return None
