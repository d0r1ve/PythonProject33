"""Эндпоинты REST API для каталога, детализации, создания, правки и удаления рецептов."""

from typing import Any
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from apps.api.decorators import require_user_bearer
from apps.api.serializers.recipe_serializer import serialize_recipe_card, serialize_recipe_detail
from apps.orders.models import Purchase
from apps.recipes.models.favorite import Favorite
from apps.recipes.models.recipe import Recipe
from apps.recipes.services.recipe_media_sync import RecipeMediaSyncService
from apps.recipes.services.recipe_mutation import RecipeMutationService
from apps.recipes.services.recipe_query import RecipeQueryService
from apps.recipes.validators.recipe_validator import (
    validate_ingredients_payload, validate_recipe_fields, validate_steps_payload,
)
from core.http.json_responses import (
    forbidden_json, message_json, ok_json, validation_error_json,
)
from core.http.multipart_parser import (
    parse_id_list, parse_json_body, parse_nested_list,
)


@csrf_exempt
@require_user_bearer
def recipes_collection_view(request: HttpRequest) -> HttpResponse:
    """Обрабатывает GET /api/recipes и POST /api/recipes."""
    if request.method == "GET":
        return _list_recipes(request)
    if request.method == "POST":
        return _create_recipe(request)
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
        is_paid = Purchase.objects.filter(user=user, recipe=recipe, status=Purchase.STATUS_PAID).exists()
        return ok_json(serialize_recipe_detail(recipe, is_fav, is_paid))
    if recipe.user_id != user.id:
        return forbidden_json()
    if request.method in {"PUT", "PATCH"}:
        return _update_recipe(request, recipe)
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
    page_obj = paginator.get_page(min(page_num, paginator.num_pages) if paginator.count else 1)
    fav_ids = set(Favorite.objects.filter(user=user).values_list("recipe_id", flat=True))
    paid_ids = set(Purchase.objects.filter(user=user, status=Purchase.STATUS_PAID).values_list("recipe_id", flat=True))
    return ok_json({
        "current_page": page_obj.number,
        "per_page": per_page,
        "total": paginator.count,
        "last_page": paginator.num_pages,
        "data": [serialize_recipe_card(r, fav_ids, paid_ids) for r in page_obj.object_list],
    })


def _create_recipe(request: HttpRequest) -> HttpResponse:
    """Создаёт рецепт с валидацией полей, >=2 изображений, ингредиентов и шагов."""
    user = request.api_user  # type: ignore[attr-defined]
    payload, raw_ing, raw_steps, files = _extract_recipe_inputs(request)
    cleaned, errors = validate_recipe_fields(payload)
    ing_clean = validate_ingredients_payload(raw_ing, errors)
    steps_clean = validate_steps_payload(raw_steps, errors)
    media_sync = RecipeMediaSyncService()
    validated_files: list[Any] = []
    if len(files) < 2:
        errors.setdefault("images", []).append("Загрузите минимум 2 изображения рецепта.")
    else:
        try:
            validated_files = media_sync.validate_files(files)
        except ValueError as exc:
            errors.setdefault("images", []).append(str(exc))
    if errors:
        return validation_error_json(errors)
    default_idx = str(payload.get("default_image_index") or "0")
    recipe = RecipeMutationService(media_sync).create_recipe(
        user, cleaned, ing_clean, steps_clean, validated_files, f"new:{default_idx}"
    )
    return ok_json(serialize_recipe_detail(recipe, False, False), status=201)


def _update_recipe(request: HttpRequest, recipe: Recipe) -> HttpResponse:
    """Обновляет рецепт автора с пересчётом изображений и водяных знаков."""
    payload, raw_ing, raw_steps, files = _extract_recipe_inputs(request)
    cleaned, errors = validate_recipe_fields(payload)
    ing_clean = validate_ingredients_payload(raw_ing, errors)
    steps_clean = validate_steps_payload(raw_steps, errors)
    del_ids = parse_id_list(payload, "delete_image_ids")
    remaining = recipe.images.exclude(id__in=del_ids).count() + len(files)
    media_sync = RecipeMediaSyncService()
    validated_files: list[Any] = []
    if remaining < 2:
        errors.setdefault("images", []).append("У рецепта должно оставаться минимум 2 изображения.")
    elif files:
        try:
            validated_files = media_sync.validate_files(files)
        except ValueError as exc:
            errors.setdefault("images", []).append(str(exc))
    if errors:
        return validation_error_json(errors)
    default_choice = payload.get("default_image_choice")
    if not default_choice and payload.get("default_image_id"):
        default_choice = f"existing:{payload.get('default_image_id')}"
    updated = RecipeMutationService(media_sync).update_recipe(
        recipe, cleaned, ing_clean, steps_clean, validated_files, del_ids, default_choice
    )
    return ok_json(serialize_recipe_detail(updated, False, False), status=200)


def _extract_recipe_inputs(request: HttpRequest) -> tuple[Any, list[Any], list[Any], list[Any]]:
    """Унифицированно извлекает данные рецепта из multipart/form-data или JSON."""
    if request.content_type and "multipart/form-data" in request.content_type:
        if request.method in {"PUT", "PATCH"} and not request.POST:
            request._load_post_and_files()  # type: ignore[attr-defined]
        data = request.POST
        files = request.FILES.getlist("images[]") or request.FILES.getlist("images")
        return data, parse_nested_list(data, "ingredients"), parse_nested_list(data, "steps"), files
    data = parse_json_body(request)
    return data, data.get("ingredients") or [], data.get("steps") or [], []


def _bound_int(raw: Any, default: int, min_v: int, max_v: int) -> int:
    """Ограничивает целочисленный query-параметр безопасными рамками."""
    try:
        return max(min_v, min(max_v, int(str(raw))))
    except (ValueError, TypeError):
        return default
