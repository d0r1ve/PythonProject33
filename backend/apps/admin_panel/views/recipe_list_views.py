"""Список рецептов админ-панели, фильтры, пагинация по 5 и удаление/восстановление."""

from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.admin_panel.decorators import require_admin_session
from apps.recipes.models.recipe import Recipe, RecipeImage
from apps.recipes.models.taxonomy import Category
from apps.recipes.services.recipe_mutation import RecipeMutationService
from apps.recipes.services.recipe_query import RecipeQueryService
from core.formatting.time_formatter import format_cooking_time


def _pick_default_image(recipe: Recipe) -> RecipeImage | None:
    """Выбирает фото по умолчанию из предзагруженного списка без лишних SQL-запросов."""
    images = list(recipe.images.all())
    return next((img for img in images if img.is_default), images[0] if images else None)


@require_admin_session
def admin_recipes_list_view(request: HttpRequest) -> HttpResponse:
    """Отображает список рецептов по 5 на страницу с фильтрацией и сортировкой."""
    params = dict(request.GET.items())
    params["zero_price_unlimited"] = True
    qs = RecipeQueryService.filter_recipes(params, include_deleted=True)
    paginator = Paginator(qs, 5)
    page_obj = paginator.get_page(request.GET.get("page") or 1)
    rows = [
        {
            "recipe": r,
            "formatted_time": format_cooking_time(r.cooking_time),
            "default_img": _pick_default_image(r),
        }
        for r in page_obj.object_list
    ]
    query_no_page = request.GET.copy()
    query_no_page.pop("page", None)
    return render(
        request,
        "admin_panel/recipes/list.html",
        {
            "page_title": "Рецепты",
            "active_nav": "recipes",
            "rows": rows,
            "page_obj": page_obj,
            "query_string": query_no_page.urlencode(),
            "categories": Category.objects.all().order_by("name"),
            "filters": {
                "difficulty": request.GET.get("difficulty", ""),
                "time_range": request.GET.get("time_range", ""),
                "category_id": request.GET.get("category_id", ""),
                "price_max": request.GET.get("price_max", ""),
                "sort": request.GET.get("sort", "newest_desc"),
            },
        },
    )


@require_POST
@require_admin_session
def admin_recipe_soft_delete_view(request: HttpRequest, recipe_id: int) -> HttpResponse:
    """Мягко удаляет рецепт с сохранением записи и файлов."""
    recipe = get_object_or_404(Recipe, id=recipe_id)
    RecipeMutationService().soft_delete(recipe)
    return redirect("admin_recipes")


@require_POST
@require_admin_session
def admin_recipe_restore_view(request: HttpRequest, recipe_id: int) -> HttpResponse:
    """Восстанавливает мягко удалённый рецепт."""
    recipe = get_object_or_404(Recipe, id=recipe_id)
    RecipeMutationService().restore(recipe)
    return redirect("admin_recipes")


@require_POST
@require_admin_session
def admin_recipe_hard_delete_view(request: HttpRequest, recipe_id: int) -> HttpResponse:
    """Окончательно удаляет рецепт из БД и стирает все файлы с диска."""
    recipe = get_object_or_404(Recipe, id=recipe_id)
    RecipeMutationService().hard_delete(recipe)
    return redirect("admin_recipes")
