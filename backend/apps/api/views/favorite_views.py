"""Эндпоинты REST API для работы с избранными рецептами."""

from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from apps.api.decorators import require_user_bearer
from apps.api.serializers.recipe_serializer import serialize_recipe_card
from apps.orders.models import Purchase
from apps.recipes.models.recipe import Recipe
from apps.recipes.services.favorite_service import (
    FavoriteAlreadyExistsError, FavoriteService,
)
from core.http.json_responses import message_json, ok_json, validation_error_json
from core.http.multipart_parser import parse_json_body


@csrf_exempt
@require_user_bearer
def favorites_collection_view(request: HttpRequest) -> HttpResponse:
    """GET /api/favorites и POST /api/favorites."""
    user = request.api_user  # type: ignore[attr-defined]
    if request.method == "GET":
        recipes = FavoriteService.list_favorite_recipes(user)
        fav_ids = {r.id for r in recipes}
        paid_ids = set(
            Purchase.objects.filter(user=user, status=Purchase.STATUS_PAID).values_list("recipe_id", flat=True)
        )
        return ok_json({"total": len(recipes), "data": [serialize_recipe_card(r, fav_ids, paid_ids) for r in recipes]})
    if request.method == "POST":
        data = parse_json_body(request)
        raw_id = str(data.get("recipe_id") or "")
        if not raw_id.isdigit():
            return validation_error_json({"recipe_id": ["Укажите корректный recipe_id."]})
        recipe = Recipe.objects.filter(id=int(raw_id), deleted_at__isnull=True).first()
        if not recipe:
            return message_json("Recipe not found", 404)
        try:
            FavoriteService.add_favorite(user, recipe)
        except FavoriteAlreadyExistsError as exc:
            return message_json(str(exc), 409)
        return ok_json({"message": "Added to favorites", "recipe_id": recipe.id}, status=201)
    return message_json("Method not allowed", 405)


@csrf_exempt
@require_user_bearer
def favorite_item_view(request: HttpRequest, recipe_id: int) -> HttpResponse:
    """DELETE /api/favorites/{recipeId}."""
    if request.method != "DELETE":
        return message_json("Method not allowed", 405)
    user = request.api_user  # type: ignore[attr-defined]
    if not FavoriteService.remove_favorite(user, recipe_id):
        return message_json("Favorite not found", 404)
    return ok_json({"message": "Removed from favorites"})
