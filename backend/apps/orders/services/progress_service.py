"""Сервис отметки шагов приготовления и расчёта прогресса по покупке."""

from typing import Any
from apps.accounts.models import User
from apps.orders.models import Purchase, PurchaseStepProgress
from apps.recipes.models.recipe import Step


class PurchaseRequiredError(Exception):
    """Ошибка доступа при попытке отметить шаг без оплаченной покупки."""


class StepProgressService:
    """Управляет статусами выполнения шагов купленного рецепта."""

    @staticmethod
    def set_step_completed(
        user: User,
        recipe_id: int,
        step: Step,
        completed: bool,
    ) -> PurchaseStepProgress:
        """Отмечает шаг выполненным только при наличии оплаченного заказа."""
        paid_purchase = (
            Purchase.objects.filter(
                user=user,
                recipe_id=recipe_id,
                status=Purchase.STATUS_PAID,
            )
            .order_by("-paid_at", "-id")
            .first()
        )
        if not paid_purchase:
            raise PurchaseRequiredError("Forbidden for you")
        progress, _ = PurchaseStepProgress.objects.update_or_create(
            purchase=paid_purchase,
            step=step,
            defaults={"completed": completed},
        )
        return progress

    @staticmethod
    def build_progress(purchase: Purchase) -> dict[str, Any]:
        """Собирает сводку прогресса и список шагов для конкретной покупки."""
        steps = list(purchase.recipe.steps.all().order_by("order", "id"))
        done_ids = {
            row.step_id
            for row in PurchaseStepProgress.objects.filter(purchase=purchase, completed=True)
        }
        items = [
            {
                "id": step.id,
                "title": step.title,
                "description": step.description,
                "order": step.order,
                "completed": step.id in done_ids,
            }
            for step in steps
        ]
        completed_count = sum(1 for item in items if item["completed"])
        return {
            "purchase_id": purchase.id,
            "recipe_id": purchase.recipe_id,
            "status": purchase.status,
            "total_steps": len(items),
            "completed_steps": completed_count,
            "steps": items,
        }
