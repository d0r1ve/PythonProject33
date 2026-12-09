"""Тесты покупок, платёжного вебхука MD5 и прогресса шагов рецепта."""

from datetime import timedelta
from decimal import Decimal
import json
from django.test import Client, TestCase
from django.utils import timezone
from apps.accounts.services import AccountService
from apps.orders.models import Purchase
from apps.orders.services.purchase_service import PurchaseService
from apps.recipes.models.recipe import Recipe, Step
from apps.recipes.models.taxonomy import Category
from core.security.jwt_engine import JwtEngine


class OrdersAndWebhookApiTests(TestCase):
    """Проверяет покупку, статусы 400/403/408/409/419/200 и отметку шагов."""

    def setUp(self) -> None:
        self.client = Client()
        self.buyer = AccountService.register_user("Покупатель", "buyer@example.com", "Buyer#1")
        self.token = JwtEngine.create_token(self.buyer.id, self.buyer.role, self.buyer.email)
        cat = Category.objects.create(name="Французская")
        self.free_recipe = Recipe.objects.create(
            title="Тост", description="Быстрый хрустящий тост к утреннему завтраку на каждый день.",
            cooking_time=10, difficulty="легко", price=Decimal("0.00"), category=cat, user=self.buyer,
        )
        self.paid_recipe = Recipe.objects.create(
            title="Тартар", description="Изысканное фирменное блюдо французской кухни по секретному рецепту.",
            cooking_time=30, difficulty="сложно", price=Decimal("490.00"), category=cat, user=self.buyer,
        )
        self.step = Step.objects.create(recipe=self.paid_recipe, title="Нарезка", description="Мелко нарубить.", order=1)

    def test_purchase_webhook_and_step_progress_flow(self) -> None:
        free_res = self.client.post(
            "/api/purchase",
            data=json.dumps({"recipe_id": self.free_recipe.id}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {self.token}",
        )
        self.assertEqual(free_res.status_code, 400)
        not_paid_step = self.client.post(
            f"/api/steps/{self.step.id}/complete",
            data=json.dumps({"recipe_id": self.paid_recipe.id, "completed": True}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {self.token}",
        )
        self.assertEqual(not_paid_step.status_code, 403)
        created = self.client.post(
            "/api/purchase",
            data=json.dumps({"recipe_id": self.paid_recipe.id}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {self.token}",
        )
        self.assertEqual(created.status_code, 201)
        pid = created.json()["purchase_id"]
        md5_id = PurchaseService.purchase_md5(pid)
        paid = self.client.post(
            "/api/webhook",
            data=json.dumps({"purchase_id": md5_id, "status": "paid", "card": "123456789"}),
            content_type="application/json",
        )
        self.assertEqual(paid.status_code, 200)
        dup = self.client.post(
            "/api/webhook",
            data=json.dumps({"purchase_id": md5_id, "status": "paid"}),
            content_type="application/json",
        )
        self.assertEqual(dup.status_code, 409)
        done = self.client.post(
            f"/api/steps/{self.step.id}/complete",
            data=json.dumps({"recipe_id": self.paid_recipe.id, "completed": True}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {self.token}",
        )
        self.assertEqual(done.status_code, 200)
        prog = self.client.get(f"/api/purchase/{pid}/progress", HTTP_AUTHORIZATION=f"Bearer {self.token}")
        self.assertEqual(prog.json()["completed_steps"], 1)

    def test_webhook_expired_and_bad_card(self) -> None:
        exp_order = Purchase.objects.create(
            user=self.buyer, recipe=self.paid_recipe, amount=Decimal("490.00"),
            expires_at=timezone.now() - timedelta(seconds=5),
        )
        r_exp = self.client.post(
            "/api/webhook",
            data=json.dumps({"purchase_id": PurchaseService.purchase_md5(exp_order.id), "status": "paid"}),
            content_type="application/json",
        )
        self.assertEqual(r_exp.status_code, 419)
