"""Обработчик платёжного вебхука с проверкой MD5, срока и номера карты."""

from dataclasses import dataclass
from django.utils import timezone
from apps.orders.models import Purchase
from apps.orders.services.purchase_service import PurchaseService

VALID_TEST_CARD = "123456789"


@dataclass(frozen=True)
class WebhookOutcome:
    """Результат обработки платёжного вебхука со статус-кодом регламента."""

    status_code: int
    message: str


class WebhookService:
    """Сверяет MD5 purchase_id, статус, срок 1 минуту и валидность карты."""

    @classmethod
    def process_payment(
        cls,
        purchase_hash: str,
        requested_status: str,
        card_number: str | None = None,
    ) -> WebhookOutcome:
        """Обновляет статус заказа по правилам 200/404/408/409/419."""
        purchase = cls._find_by_md5(purchase_hash)
        if purchase is None:
            return WebhookOutcome(404, "Purchase not found")
        if purchase.status == Purchase.STATUS_PAID:
            return WebhookOutcome(409, "Already paid")
        now = timezone.now()
        if purchase.status == Purchase.STATUS_EXPIRED or now > purchase.expires_at:
            if purchase.status != Purchase.STATUS_EXPIRED:
                purchase.status = Purchase.STATUS_EXPIRED
                purchase.save(update_fields=["status"])
            return WebhookOutcome(419, "Payment expired")
        if purchase.status == Purchase.STATUS_FAILED:
            return WebhookOutcome(408, "Payment failed")
        card_invalid = card_number is not None and str(card_number).strip() != VALID_TEST_CARD
        if requested_status == Purchase.STATUS_FAILED or card_invalid:
            purchase.status = Purchase.STATUS_FAILED
            purchase.save(update_fields=["status"])
            return WebhookOutcome(408, "Payment failed")
        purchase.status = Purchase.STATUS_PAID
        purchase.paid_at = now
        purchase.save(update_fields=["status", "paid_at"])
        return WebhookOutcome(200, "Success")

    @staticmethod
    def _find_by_md5(purchase_hash: str) -> Purchase | None:
        """Ищет заказ по точному совпадению MD5-хеша от числового ID."""
        target = purchase_hash.strip().lower()
        if len(target) != 32:
            return None
        for purchase in Purchase.objects.only("id", "status", "expires_at", "paid_at"):
            if PurchaseService.purchase_md5(purchase.id) == target:
                return purchase
        return None
