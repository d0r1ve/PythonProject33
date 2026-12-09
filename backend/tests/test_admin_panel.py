"""Тесты серверной админ-панели /admin: доступ, редирект, категории и заказы."""

from datetime import timedelta
from decimal import Decimal
from django.test import Client, TestCase
from django.utils import timezone
from apps.accounts.services import AccountService
from apps.orders.models import Purchase
from apps.recipes.models.recipe import Recipe, RecipeIngredient
from apps.recipes.models.taxonomy import Category, Ingredient


class AdminPanelTests(TestCase):
    """Проверяет редирект /admin, авторизацию, защиту категорий и заказы."""

    def setUp(self) -> None:
        self.client = Client()
        self.user = AccountService.register_user("Юзер", "user@example.com", "User#1")

    def test_admin_without_slash_redirects_to_admin(self) -> None:
        res = self.client.get("/admin")
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res["Location"], "/admin/")
        followed = self.client.get("/admin", follow=True)
        self.assertEqual(followed.status_code, 200)
        self.assertContains(followed, "Вход в панель администратора")

    def test_admin_login_and_user_rejection(self) -> None:
        bad = self.client.post("/admin/login/", {"email": "admin@champ2026.lan", "password": "bad"})
        self.assertContains(bad, "Неправильный логин или пароль")
        user_try = self.client.post("/admin/login/", {"email": "user@example.com", "password": "User#1"})
        self.assertEqual(user_try.status_code, 200)
        self.assertNotIn("admin_user_id", self.client.session)
        ok = self.client.post("/admin/login/", {"email": "admin@champ2026.lan", "password": "champ2026"})
        self.assertRedirects(ok, "/admin/recipes/")

    def test_category_protect_ingredient_cascade_and_order_delete(self) -> None:
        self.client.post("/admin/login/", {"email": "admin@champ2026.lan", "password": "champ2026"})
        cat, _ = Category.objects.get_or_create(name="Грузинская")
        ing, _ = Ingredient.objects.get_or_create(title="Кинза", defaults={"unit": "шт"})
        recipe = Recipe.objects.create(
            title="Хинкали",
            description="Сочные традиционные грузинские хинкали с ароматной зеленью внутри.",
            cooking_time=45,
            difficulty="средне",
            price=Decimal("200.00"),
            category=cat,
            user=self.user,
        )
        RecipeIngredient.objects.create(recipe=recipe, ingredient=ing, quantity=Decimal("2.0"), unit="шт")
        self.client.post(f"/admin/categories/{cat.id}/delete/")
        self.assertTrue(Category.objects.filter(id=cat.id).exists())
        self.client.post(f"/admin/ingredients/{ing.id}/delete/")
        self.assertFalse(RecipeIngredient.objects.filter(recipe=recipe).exists())
        paid = Purchase.objects.create(
            user=self.user, recipe=recipe, amount=Decimal("200.00"),
            status="paid", expires_at=timezone.now() + timedelta(minutes=1),
        )
        failed = Purchase.objects.create(
            user=self.user, recipe=recipe, amount=Decimal("200.00"),
            status="failed", expires_at=timezone.now() + timedelta(minutes=1),
        )
        self.assertEqual(self.client.post(f"/admin/orders/{paid.id}/delete/").status_code, 403)
        self.client.post(f"/admin/orders/{failed.id}/delete/")
        self.assertFalse(Purchase.objects.filter(id=failed.id).exists())
