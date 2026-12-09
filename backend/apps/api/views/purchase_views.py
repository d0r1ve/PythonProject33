"""Эндпоинты REST API для создания и просмотра покупок пользователя."""

from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from apps.api.decorators import require_user_bearer
from apps.api.serializers.order_serializer import serialize_purchase_summary
from apps.orders.models import Purchase
from apps.orders.services.purchase_service import (
    FreeRecipePurchaseError, PurchaseService,
)
from apps.recipes.models.recipe import Recipe
from core.http.json_responses import (
    forbidden_json, message_json, ok_json, validation_error_json,
)
from core.http.multipart_parser import parse_json_body


@csrf_exempt
@require_POST
@require_user_bearer
def purchase_create_view(request: HttpRequest) -> HttpResponse:
    """POST /api/purchase: создаёт заказ со сроком 1 минута и возвращает payment_link."""
    data = parse_json_body(request)
    raw_id = str(data.get("recipe_id") or "")
    if not raw_id.isdigit():
        return validation_error_json({"recipe_id": ["Укажите корректный recipe_id."]})
    recipe = Recipe.objects.filter(id=int(raw_id), deleted_at__isnull=True).first()
    if not recipe:
        return message_json("Recipe not found", 404)
    user = request.api_user  # type: ignore[attr-defined]
    try:
        purchase = PurchaseService.create_purchase(user, recipe)
    except FreeRecipePurchaseError as exc:
        return message_json(str(exc), 400)
    return ok_json({
        "purchase_id": purchase.id,
        "purchase_hash": PurchaseService.purchase_md5(purchase.id),
        "status": purchase.status,
        "expires_at": purchase.expires_at.isoformat(),
        "payment_link": PurchaseService.build_payment_link(request, purchase),
    }, status=201)


@require_GET
@require_user_bearer
def purchases_list_view(request: HttpRequest) -> HttpResponse:
    """GET /api/purchases: список всех заказов текущего пользователя."""
    user = request.api_user  # type: ignore[attr-defined]
    purchases = PurchaseService.list_user_purchases(user)
    return ok_json({"data": [serialize_purchase_summary(request, p) for p in purchases]})


@require_GET
@require_user_bearer
def purchase_detail_view(request: HttpRequest, purchase_id: int) -> HttpResponse:
    """GET /api/purchase/{id}: детальная информация по покупке и отметкам шагов."""
    PurchaseService.expire_stale_purchases()
    purchase = (
        Purchase.objects.select_related("recipe", "recipe__category")
        .prefetch_related("recipe__images", "recipe__steps", "step_progress")
        .filter(id=purchase_id)
        .first()
    )
    if not purchase:
        return message_json("Purchase not found", 404)
    user = request.api_user  # type: ignore[attr-defined]
    if purchase.user_id != user.id:
        return forbidden_json()
    return ok_json(serialize_purchase_summary(request, purchase))
