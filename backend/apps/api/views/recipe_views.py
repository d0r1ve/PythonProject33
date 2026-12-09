"""Эндпоинты REST API для списка, детализации и удаления рецептов."""

from typing import Any
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from apps.api.decorators import require_user_bearer
from apps.api.serializers.recipe_serializer import (
    serialize_recipe_card,
    serialize_recipe_detail,
)
from apps.api.views.recipe_mutations import (
    create_recipe_response,
    update_recipe_response,
)
from apps.orders.models import Purchase
from apps.recipes.models.favorite import Favorite
from apps.recipes.models.recipe import Recipe
from apps.recipes.services.recipe_mutation import RecipeMutationService
from apps.recipes.services.recipe_query import RecipeQueryService
from core.http.json_responses import forbidden_json, message_json, ok_json
from core.http.multipart_parser import parse_id_list


@csrf_exempt
@require_user_bearer
def recipes_collection_view(request: HttpRequest) -> HttpResponse:
    """Обрабатывает GET /api/recipes и POST /api/recipes."""
    user = request.api_user  # type: ignore[attr-defined]
    if request.method == "GET":
        return _list_recipes(request)
    if request.method == "POST":
        return create_recipe_response(request, user)
    return message_json("Method not allowed", 405)


@csrf_exempt
@require_user_bearer
def recipe_item_view(request: HttpRequest, recipe_id: int) -> HttpResponse:
    """Обрабатывает GET, PUT, PATCH и DELETE /api/recipes/{id}."""
    recipe = Recipe.objects.select_related("category", "user").filter(
        id=recipe_id, deleted_at__isnull=True
    ).first()
    if not recipe:
        return message_json("Recipe not found", 404)
    user = request.api_user  # type: ignore[attr-defined]
    if request.method == "GET":
        is_fav = Favorite.objects.filter(user=user, recipe=recipe).exists()
        is_paid = Purchase.objects.filter(
            user=user, recipe=recipe, status=Purchase.STATUS_PAID
        ).exists()
        return ok_json(serialize_recipe_detail(recipe, is_fav, is_paid))
    if recipe.user_id != user.id:
        return forbidden_json()
    if request.method in {"PUT", "PATCH"}:
        return update_recipe_response(request, user, recipe)
    if request.method == "DELETE":
        RecipeMutationService().soft_delete(recipe)
        return ok_json({"message": "Deleted"})
    return message_json("Method not allowed", 405)


def _list_recipes(request: HttpRequest) -> HttpResponse:
    """Возвращает пагинированный список активных рецептов."""
    user = request.api_user  # type: ignore[attr-defined]
    ing_ids = parse_id_list(request.GET, "ingredients")
    owner_id = user.id if request.GET.get("my") in {"1", "true"} else None
    qs = RecipeQueryService.filter_recipes(
        request.GET, include_deleted=False, ingredient_ids=ing_ids, owner_id=owner_id
    )
    per_page = _bound_int(request.GET.get("per_page"), default=5, min_v=1, max_v=50)
    page_num = _bound_int(request.GET.get("page"), default=1, min_v=1, max_v=10000)
    paginator = Paginator(qs, per_page)
    target_page = min(page_num, paginator.num_pages) if paginator.count else 1
    page_obj = paginator.get_page(target_page)
    fav_ids = set(Favorite.objects.filter(user=user).values_list("recipe_id", flat=True))
    paid_ids = set(
        Purchase.objects.filter(user=user, status=Purchase.STATUS_PAID).values_list(
            "recipe_id", flat=True
        )
    )
    return ok_json({
        "current_page": page_obj.number,
        "per_page": per_page,
        "total": paginator.count,
        "last_page": paginator.num_pages,
        "data": [serialize_recipe_card(r, fav_ids, paid_ids) for r in page_obj.object_list],
    })


def _bound_int(raw: Any, default: int, min_v: int, max_v: int) -> int:
    """Ограничивает целочисленный query-параметр безопасными рамками."""
    try:
        return max(min_v, min(max_v, int(str(raw))))
    except (ValueError, TypeError):
        return default
