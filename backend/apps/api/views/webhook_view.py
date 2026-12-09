"""Публичный эндпоинт платёжного вебхука POST /api/webhook."""

from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from apps.orders.models import Purchase
from apps.orders.services.webhook_service import WebhookService
from core.http.json_responses import message_json, validation_error_json
from core.http.multipart_parser import parse_json_body


@csrf_exempt
@require_POST
def payment_webhook_view(request: HttpRequest) -> HttpResponse:
    """Принимает MD5 purchase_id, status и card; возвращает 200/404/408/409/419."""
    data = parse_json_body(request)
    purchase_hash = str(data.get("purchase_id") or "").strip()
    status_val = str(data.get("status") or "").strip()
    errors: dict[str, list[str]] = {}
    if not purchase_hash:
        errors.setdefault("purchase_id", []).append("purchase_id обязателен.")
    if status_val not in {Purchase.STATUS_PAID, Purchase.STATUS_FAILED}:
        errors.setdefault("status", []).append("Статус должен быть paid или failed.")
    if errors:
        return validation_error_json(errors)
    card = data.get("card") if "card" in data else data.get("card_number")
    outcome = WebhookService.process_payment(
        purchase_hash=purchase_hash,
        requested_status=status_val,
        card_number=str(card) if card is not None else None,
    )
    return message_json(outcome.message, status=outcome.status_code)
