"""Управление категориями в административной панели."""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.admin_panel.decorators import require_admin_session
from apps.recipes.models.taxonomy import Category
from apps.recipes.services.taxonomy_service import (
    CategoryHasRecipesError, TaxonomyService,
)
from apps.recipes.validators.taxonomy_validator import validate_category_name


@require_admin_session
def admin_categories_view(request: HttpRequest) -> HttpResponse:
    """Список, создание и редактирование категорий с валидацией на сервере."""
    edit_id = request.GET.get("edit")
    editing = Category.objects.filter(id=int(edit_id)).first() if edit_id and edit_id.isdigit() else None
    errors: dict[str, list[str]] = {}
    name_val = editing.name if editing else ""
    delete_error = request.session.pop("category_delete_error", "")
    if request.method == "POST":
        target_id = request.POST.get("category_id", "")
        editing = Category.objects.filter(id=int(target_id)).first() if target_id.isdigit() else None
        name_val = request.POST.get("name", "")
        errors = validate_category_name(name_val, exclude_id=editing.id if editing else None)
        if not errors:
            if editing:
                TaxonomyService.update_category(editing, name_val)
            else:
                TaxonomyService.create_category(name_val)
            return redirect("admin_categories")
    return render(
        request,
        "admin_panel/categories/list.html",
        {
            "page_title": "Категории",
            "active_nav": "categories",
            "categories": TaxonomyService.list_categories(),
            "editing": editing,
            "name_val": name_val,
            "errors": errors,
            "delete_error": delete_error,
        },
    )


@require_POST
@require_admin_session
def admin_category_delete_view(request: HttpRequest, category_id: int) -> HttpResponse:
    """Удаляет пустую категорию; при наличии рецептов сохраняет понятное предупреждение."""
    category = get_object_or_404(Category, id=category_id)
    try:
        TaxonomyService.delete_category(category)
    except CategoryHasRecipesError as exc:
        request.session["category_delete_error"] = str(exc)
    return redirect("admin_categories")
