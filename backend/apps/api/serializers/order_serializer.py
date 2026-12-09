"""JSON-сериализация заказов и прогресса выполнения шагов."""

from typing import Any
from django.http import HttpRequest
from apps.orders.models import Purchase
from apps.orders.services.progress_service import StepProgressService
from apps.orders.services.purchase_service import PurchaseService
from apps.api.serializers.recipe_serializer import serialize_recipe_card


def serialize_purchase_summary(request: HttpRequest, purchase: Purchase) -> dict[str, Any]:
    """Сериализует элемент списка покупок пользователя с прогрессом."""
    progress = StepProgressService.build_progress(purchase)
    return {
        "id": purchase.id,
        "purchase_hash": PurchaseService.purchase_md5(purchase.id),
        "status": purchase.status,
        "amount": str(purchase.amount),
        "paid_at": purchase.paid_at.isoformat() if purchase.paid_at else None,
        "expires_at": purchase.expires_at.isoformat(),
        "created_at": purchase.created_at.isoformat(),
        "payment_link": (
            PurchaseService.build_payment_link(request, purchase)
            if purchase.status == Purchase.STATUS_PENDING
            else None
        ),
        "recipe": serialize_recipe_card(purchase.recipe),
        "total_steps": progress["total_steps"],
        "completed_steps": progress["completed_steps"],
        "steps": progress["steps"],
    }
