"""Сервис создания заказов, актуализации сроков оплаты и выдачи ссылок."""

import hashlib
from datetime import timedelta
from urllib.parse import quote
from django.conf import settings
from django.http import HttpRequest
from django.utils import timezone
from apps.accounts.models import User
from apps.orders.models import Purchase
from apps.recipes.models.recipe import Recipe


class FreeRecipePurchaseError(Exception):
    """Ошибка при попытке создать заказ для бесплатного рецепта."""


class PurchaseService:
    """Управляет заказами пользователей и сроками их жизни."""

    @staticmethod
    def expire_stale_purchases() -> None:
        """Переводит просроченные pending-заказы в статус expired."""
        now = timezone.now()
        Purchase.objects.filter(status=Purchase.STATUS_PENDING, expires_at__lt=now).update(
            status=Purchase.STATUS_EXPIRED
        )

    @staticmethod
    def purchase_md5(purchase_id: int) -> str:
        """Вычисляет MD5-хеш числового идентификатора заказа."""
        return hashlib.md5(str(purchase_id).encode("utf-8")).hexdigest()

    @classmethod
    def build_payment_link(cls, request: HttpRequest, purchase: Purchase) -> str:
        """Формирует фиктивную ссылку оплаты с MD5 заказа и URL вебхука."""
        purchase_hash = cls.purchase_md5(purchase.id)
        webhook_url = request.build_absolute_uri("/api/webhook")
        base_url = settings.PUBLIC_FRONTEND_URL or request.build_absolute_uri("/").rstrip("/")
        return (
            f"{base_url}/pay?purchase_id={purchase_hash}"
            f"&webhook={quote(webhook_url, safe='')}&amount={purchase.amount}"
        )

    @classmethod
    def create_purchase(cls, user: User, recipe: Recipe) -> Purchase:
        """Создаёт pending-покупку с окном оплаты 1 минута или отклоняет бесплатный рецепт."""
        cls.expire_stale_purchases()
        if recipe.price <= 0:
            raise FreeRecipePurchaseError("This recipe is free")
        now = timezone.now()
        return Purchase.objects.create(
            user=user,
            recipe=recipe,
            amount=recipe.price,
            status=Purchase.STATUS_PENDING,
            expires_at=now + timedelta(minutes=1),
        )

    @classmethod
    def list_user_purchases(cls, user: User) -> list[Purchase]:
        """Возвращает покупки пользователя с актуальным статусом истечения."""
        cls.expire_stale_purchases()
        return list(
            Purchase.objects.filter(user=user)
            .select_related("recipe", "recipe__category")
            .prefetch_related("recipe__images", "recipe__steps", "step_progress")
            .order_by("-created_at", "-id")
        )
