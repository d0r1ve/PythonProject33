"""Справочники категорий и ингредиентов для SPA."""

from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_GET
from apps.api.decorators import require_user_bearer
from apps.recipes.services.taxonomy_service import TaxonomyService
from core.http.json_responses import ok_json


@require_GET
@require_user_bearer
def categories_list_view(request: HttpRequest) -> HttpResponse:
    """Возвращает все категории кухни."""
    items = [{"id": c.id, "name": c.name} for c in TaxonomyService.list_categories()]
    return ok_json({"data": items})


@require_GET
@require_user_bearer
def ingredients_list_view(request: HttpRequest) -> HttpResponse:
    """Возвращает все ингредиенты с единицами измерения."""
    items = [
        {"id": i.id, "title": i.title, "unit": i.unit}
        for i in TaxonomyService.list_ingredients()
    ]
    return ok_json({"data": items})
