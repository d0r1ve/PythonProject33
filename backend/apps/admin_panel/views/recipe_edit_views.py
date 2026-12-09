"""Создание и редактирование рецепта в административной панели."""

from typing import Any
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from apps.admin_panel.decorators import require_admin_session
from apps.admin_panel.form_parsers import extract_admin_recipe_data
from apps.recipes.models.recipe import Recipe
from apps.recipes.models.taxonomy import ALLOWED_UNITS, Category, Ingredient
from apps.recipes.services.recipe_media_sync import RecipeMediaSyncService
from apps.recipes.services.recipe_mutation import RecipeMutationService
from apps.recipes.validators.recipe_validator import (
    validate_ingredients_payload, validate_recipe_fields, validate_steps_payload,
)


@require_admin_session
def admin_recipe_create_view(request: HttpRequest) -> HttpResponse:
    """Создаёт рецепт через админ-панель с валидацией и выбором фото по умолчанию."""
    return _handle_form(request, recipe=None)


@require_admin_session
def admin_recipe_edit_view(request: HttpRequest, recipe_id: int) -> HttpResponse:
    """Редактирует рецепт и обновляет водяной знак при изменении названия."""
    recipe = get_object_or_404(Recipe.objects.prefetch_related("images", "steps", "recipe_ingredients"), id=recipe_id)
    return _handle_form(request, recipe=recipe)


def _handle_form(request: HttpRequest, recipe: Recipe | None) -> HttpResponse:
    """Общая логика валидации и сохранения формы создания/правки рецепта."""
    errors: dict[str, list[str]] = {}
    parsed = _initial_form_data(recipe)
    if request.method == "POST":
        parsed = extract_admin_recipe_data(request)
        cleaned, errors = validate_recipe_fields(parsed["fields"])
        ing_clean = validate_ingredients_payload(parsed["ingredients"], errors)
        steps_clean = validate_steps_payload(parsed["steps"], errors)
        media_sync = RecipeMediaSyncService()
        validated_files, existing_count = [], (recipe.images.exclude(id__in=parsed["delete_image_ids"]).count() if recipe else 0)
        if existing_count + len(parsed["files"]) < 2:
            errors.setdefault("images", []).append("Необходимо минимум 2 изображения рецепта.")
        elif parsed["files"]:
            try:
                validated_files = media_sync.validate_files(parsed["files"])
            except ValueError as exc:
                errors.setdefault("images", []).append(str(exc))
        if not errors:
            service = RecipeMutationService(media_sync)
            admin_user = request.admin_user  # type: ignore[attr-defined]
            if recipe is None:
                service.create_recipe(admin_user, cleaned, ing_clean, steps_clean, validated_files, parsed["default_choice"])
            else:
                service.update_recipe(recipe, cleaned, ing_clean, steps_clean, validated_files, parsed["delete_image_ids"], parsed["default_choice"])
            return redirect("admin_recipes")
    return render(request, "admin_panel/recipes/form.html", {
        "page_title": "Редактирование рецепта" if recipe else "Создание рецепта",
        "active_nav": "recipes",
        "recipe": recipe,
        "form_data": parsed,
        "errors": errors,
        "categories": Category.objects.all().order_by("name"),
        "all_ingredients": Ingredient.objects.all().order_by("title"),
        "allowed_units": ALLOWED_UNITS,
    })


def _initial_form_data(recipe: Recipe | None) -> dict[str, Any]:
    """Подготавливает начальные значения полей формы для GET-запроса."""
    if recipe is None:
        return {"fields": {}, "ingredients": [], "steps": [], "default_choice": "new:0"}
    default_img = next((i for i in recipe.images.all() if i.is_default), None)
    return {
        "fields": {
            "title": recipe.title,
            "description": recipe.description,
            "cooking_time": recipe.cooking_time,
            "difficulty": recipe.difficulty,
            "price": "" if recipe.price == 0 else str(recipe.price),
            "category_id": recipe.category_id,
        },
        "ingredients": [
            {"id": str(link.ingredient_id), "quantity": str(link.quantity), "unit": link.unit}
            for link in recipe.recipe_ingredients.all()
        ],
        "steps": [
            {"title": s.title, "description": s.description}
            for s in recipe.steps.all().order_by("order", "id")
        ],
        "default_choice": f"existing:{default_img.id}" if default_img else "new:0",
    }
