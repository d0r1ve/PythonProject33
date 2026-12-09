"""Обработчики создания и редактирования рецептов в REST API."""

from typing import Any
from django.http import HttpRequest, HttpResponse
from apps.accounts.models import User
from apps.api.serializers.recipe_serializer import serialize_recipe_detail
from apps.orders.models import Purchase
from apps.recipes.models.favorite import Favorite
from apps.recipes.models.recipe import Recipe
from apps.recipes.services.recipe_media_sync import RecipeMediaSyncService
from apps.recipes.services.recipe_mutation import RecipeMutationService
from apps.recipes.validators.recipe_validator import (
    validate_ingredients_payload,
    validate_recipe_fields,
    validate_steps_payload,
)
from core.http.json_responses import ok_json, validation_error_json
from core.http.multipart_parser import (
    parse_id_list,
    parse_json_body,
    parse_multipart_request,
    parse_nested_list,
)


def create_recipe_response(request: HttpRequest, user: User) -> HttpResponse:
    """Создаёт рецепт с валидацией полей, >=2 фото, ингредиентов и шагов."""
    payload, raw_ing, raw_steps, files = extract_recipe_inputs(request)
    cleaned, errors = validate_recipe_fields(payload)
    ing_clean = validate_ingredients_payload(raw_ing, errors)
    steps_clean = validate_steps_payload(raw_steps, errors)
    media_sync = RecipeMediaSyncService()
    validated_files = _validate_files_count(files, len(files), media_sync, errors)
    if errors:
        return validation_error_json(errors)
    default_idx = str(payload.get("default_image_index") or "0")
    recipe = RecipeMutationService(media_sync).create_recipe(
        user, cleaned, ing_clean, steps_clean, validated_files, f"new:{default_idx}"
    )
    return ok_json(serialize_recipe_detail(recipe, False, False), status=201)


def update_recipe_response(
    request: HttpRequest,
    user: User,
    recipe: Recipe,
) -> HttpResponse:
    """Обновляет рецепт автора, медиа и возвращает реальные флаги состояния."""
    payload, raw_ing, raw_steps, files = extract_recipe_inputs(request)
    cleaned, errors = validate_recipe_fields(payload)
    ing_clean = validate_ingredients_payload(raw_ing, errors)
    steps_clean = validate_steps_payload(raw_steps, errors)
    del_ids = parse_id_list(payload, "delete_image_ids")
    remaining = recipe.images.exclude(id__in=del_ids).count() + len(files)
    media_sync = RecipeMediaSyncService()
    validated_files = _validate_files_count(files, remaining, media_sync, errors)
    if errors:
        return validation_error_json(errors)
    updated = RecipeMutationService(media_sync).update_recipe(
        recipe,
        cleaned,
        ing_clean,
        steps_clean,
        validated_files,
        del_ids,
        _resolve_default_choice(payload),
    )
    is_fav = Favorite.objects.filter(user=user, recipe=updated).exists()
    is_paid = Purchase.objects.filter(
        user=user, recipe=updated, status=Purchase.STATUS_PAID
    ).exists()
    return ok_json(serialize_recipe_detail(updated, is_fav, is_paid), status=200)


def extract_recipe_inputs(
    request: HttpRequest,
) -> tuple[Any, list[Any], list[Any], list[Any]]:
    """Извлекает поля, ингредиенты, шаги и файлы из multipart или JSON."""
    if request.content_type and "multipart/form-data" in request.content_type:
        data, files_dict = parse_multipart_request(request)
        files = files_dict.getlist("images[]") or files_dict.getlist("images")
        return data, parse_nested_list(data, "ingredients"), parse_nested_list(data, "steps"), files
    data = parse_json_body(request)
    return data, data.get("ingredients") or [], data.get("steps") or [], []


def _validate_files_count(
    files: list[Any],
    total_count: int,
    media_sync: RecipeMediaSyncService,
    errors: dict[str, list[str]],
) -> list[Any]:
    """Проверяет минимальное число изображений и валидирует загруженные файлы."""
    if total_count < 2:
        errors.setdefault("images", []).append("У рецепта должно быть минимум 2 изображения.")
        return []
    if not files:
        return []
    try:
        return media_sync.validate_files(files)
    except ValueError as exc:
        errors.setdefault("images", []).append(str(exc))
        return []


def _resolve_default_choice(payload: Any) -> str | None:
    """Определяет выбранное изображение по умолчанию из полей запроса."""
    choice = str(payload.get("default_image_choice") or "").strip()
    if choice:
        return choice
    img_id = str(payload.get("default_image_id") or "").strip()
    if img_id.isdigit():
        return f"existing:{img_id}"
    idx = str(payload.get("default_image_index") or "").strip()
    if idx.isdigit():
        return f"new:{idx}"
    return None
