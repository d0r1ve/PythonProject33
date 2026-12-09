"""Управление ингредиентами в административной панели."""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.admin_panel.decorators import require_admin_session
from apps.recipes.models.taxonomy import ALLOWED_UNITS, Ingredient
from apps.recipes.services.taxonomy_service import TaxonomyService
from apps.recipes.validators.taxonomy_validator import validate_ingredient_data


@require_admin_session
def admin_ingredients_view(request: HttpRequest) -> HttpResponse:
    """Список, добавление и редактирование ингредиентов."""
    edit_id = request.GET.get("edit")
    editing = Ingredient.objects.filter(id=int(edit_id)).first() if edit_id and edit_id.isdigit() else None
    errors: dict[str, list[str]] = {}
    title_val = editing.title if editing else ""
    unit_val = editing.unit if editing else ALLOWED_UNITS[0]
    if request.method == "POST":
        target_id = request.POST.get("ingredient_id", "")
        editing = Ingredient.objects.filter(id=int(target_id)).first() if target_id.isdigit() else None
        title_val = request.POST.get("title", "")
        unit_val = request.POST.get("unit", "")
        errors = validate_ingredient_data(title_val, unit_val, exclude_id=editing.id if editing else None)
        if not errors:
            if editing:
                TaxonomyService.update_ingredient(editing, title_val, unit_val)
            else:
                TaxonomyService.create_ingredient(title_val, unit_val)
            return redirect("admin_ingredients")
    return render(
        request,
        "admin_panel/ingredients/list.html",
        {
            "page_title": "Ингредиенты",
            "active_nav": "ingredients",
            "ingredients": TaxonomyService.list_ingredients(),
            "allowed_units": ALLOWED_UNITS,
            "editing": editing,
            "title_val": title_val,
            "unit_val": unit_val,
            "errors": errors,
        },
    )


@require_POST
@require_admin_session
def admin_ingredient_delete_view(request: HttpRequest, ingredient_id: int) -> HttpResponse:
    """Удаляет ингредиент с каскадным исчезновением из всех рецептов."""
    ingredient = get_object_or_404(Ingredient, id=ingredient_id)
    TaxonomyService.delete_ingredient(ingredient)
    return redirect("admin_ingredients")
