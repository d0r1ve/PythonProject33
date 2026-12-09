"""Тесты офлайн-ресурсов, seed_demo, раздачи статики и валидации пустых строк."""

from io import StringIO
from pathlib import Path
import tempfile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from apps.accounts.models import User
from apps.accounts.services import AccountService
from apps.recipes.models.recipe import Recipe
from apps.recipes.models.taxonomy import Category
from core.media.font_resolver import load_cyrillic_font
from core.security.jwt_engine import JwtEngine
from tests.helpers import build_recipe_multipart_payload, make_test_image


class OfflineAndValidationTests(TestCase):
    """Проверяет seed_demo, /static/ без DEBUG, шрифты и валидацию списков."""

    def setUp(self) -> None:
        self.client = Client()
        self.user = AccountService.register_user("Тестер", "tester@example.com", "Test#1")
        self.token = JwtEngine.create_token(self.user.id, self.user.role, self.user.email)
        self.cat, _ = Category.objects.get_or_create(name="Русская")

    def test_seed_demo_is_idempotent_and_creates_media(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            first_out = StringIO()
            call_command("seed_demo", stdout=first_out)
            self.assertIn("Создано стартовых демо-рецептов: 3", first_out.getvalue())
            self.assertEqual(Recipe.objects.count(), 3)
            self.assertTrue(
                User.objects.filter(email="demo@champ2026.lan", role=User.ROLE_USER).exists()
            )
            for recipe in Recipe.objects.prefetch_related("images", "steps", "recipe_ingredients"):
                self.assertGreaterEqual(recipe.images.count(), 2)
                self.assertGreaterEqual(recipe.steps.count(), 1)
                self.assertGreaterEqual(recipe.recipe_ingredients.count(), 1)
                for img in recipe.images.all():
                    self.assertTrue((Path(tmp) / img.thumbnail).is_file())
            second_out = StringIO()
            call_command("seed_demo", stdout=second_out)
            self.assertIn("пропущен", second_out.getvalue())
            self.assertEqual(Recipe.objects.count(), 3)

    def test_static_served_when_debug_is_false(self) -> None:
        with override_settings(DEBUG=False):
            for static_path in (
                "/static/admin/admin.css",
                "/static/admin/vendor/bootstrap/css/bootstrap.min.css",
                "/static/admin/vendor/bootstrap/js/bootstrap.bundle.min.js",
            ):
                res = self.client.get(static_path)
                self.assertEqual(res.status_code, 200)
                res.close()

    def test_api_rejects_empty_ingredients_and_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            payload = build_recipe_multipart_payload(
                "Пустой",
                self.cat.id,
                [],
                [],
                [make_test_image("1.png"), make_test_image("2.png")],
            )
            res = self.client.post(
                "/api/recipes",
                data=payload,
                HTTP_AUTHORIZATION=f"Bearer {self.token}",
            )
            self.assertEqual(res.status_code, 422)
            errors = res.json()["errors"]
            self.assertIn("ingredients", errors)
            self.assertIn("steps", errors)

    def test_admin_keeps_empty_step_and_ingredient_rows_with_errors(self) -> None:
        self.client.post(
            "/admin/login/",
            {"email": "admin@champ2026.lan", "password": "champ2026"},
        )
        res = self.client.post(
            "/admin/recipes/create/",
            {
                "title": "Омлет",
                "description": "Быстрый сытный завтрак из свежих яиц и молока на каждый день.",
                "cooking_time": "10",
                "difficulty": "легко",
                "price": "",
                "category_id": str(self.cat.id),
                "ingredient_id": [""],
                "ingredient_quantity": [""],
                "ingredient_unit": ["шт"],
                "step_title": [""],
                "step_description": [""],
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Заголовок шага обязателен.")
        self.assertContains(res, "Описание шага обязательно.")
        self.assertContains(res, "Выберите существующий ингредиент.")

    def test_font_resolver_returns_valid_font(self) -> None:
        font = load_cyrillic_font(20)
        self.assertIsNotNone(font)
