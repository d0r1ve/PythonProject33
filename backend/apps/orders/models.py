"""Модели Purchase и PurchaseStepProgress в 3 НФ."""

from django.db import models
from apps.accounts.models import User
from apps.recipes.models.recipe import Recipe, Step


class Purchase(models.Model):
    """Заказ на покупку платного рецепта с окном оплаты 1 минута."""

    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_FAILED = "failed"
    STATUS_EXPIRED = "expired"
    STATUS_CHOICES = [
        (STATUS_PENDING, "pending"),
        (STATUS_PAID, "paid"),
        (STATUS_FAILED, "failed"),
        (STATUS_EXPIRED, "expired"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="purchases")
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="purchases")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    paid_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "purchases"
        ordering = ["-created_at", "-id"]


class PurchaseStepProgress(models.Model):
    """Фиксация выполнения каждого шага купленного рецепта в 3 НФ."""

    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name="step_progress")
    step = models.ForeignKey(Step, on_delete=models.CASCADE, related_name="purchase_progress")
    completed = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "purchase_step_progress"
        constraints = [
            models.UniqueConstraint(fields=["purchase", "step"], name="uq_purchase_step"),
        ]
