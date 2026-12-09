"""Тесты data-миграции 0002_seed_taxonomy и расширенной валидации цен."""

import tempfile
from django.test import Client, TestCase, override_settings
from apps.accounts.services import AccountService
from apps.recipes.models.taxonomy import Category, Ingredient
from core.security.jwt_engine import JwtEngine
from tests.helpers import build_recipe_multipart_payload, make_test_image


class TaxonomyAndPriceTests(TestCase):
    """Проверяет сидирование категорий/ингредиентов и обработку цен (0.000, 0, отрицательные)."""

    def setUp(self) -> None:
        self.client = Client()
        self.user = AccountService.register_user("Шеф", "shef2@example.com", "Shef#2")
        self.token = JwtEngine.create_token(self.user.id, self.user.role, self.user.email)
        self.cat, _ = Category.objects.get_or_create(name="Итальянская")
        self.ing1, _ = Ingredient.objects.get_or_create(title="Мука", defaults={"unit": "кг"})

    def test_seed_taxonomy_applied(self) -> None:
        self.assertTrue(Category.objects.filter(name="Итальянская").exists())
        self.assertTrue(Category.objects.filter(name="Русская").exists())
        self.assertTrue(Ingredient.objects.filter(title="Мука").exists())
        self.assertTrue(Ingredient.objects.filter(title="Томаты").exists())

    def test_price_validation_zero_formats_and_negative(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            for zero_price in ("0.000", "0"):
                zero_data = build_recipe_multipart_payload(
                    "Блины", self.cat.id,
                    [{"id": self.ing1.id, "quantity": 1, "unit": "кг"}],
                    [{"title": "Жарить", "description": "Жарить на сковороде."}],
                    [make_test_image("a.png"), make_test_image("b.png")],
                    price=zero_price,
                )
                res_zero = self.client.post(
                    "/api/recipes", data=zero_data, HTTP_AUTHORIZATION=f"Bearer {self.token}"
                )
                self.assertEqual(res_zero.status_code, 201)
                self.assertEqual(res_zero.json()["price"], "0.00")

            neg_data = build_recipe_multipart_payload(
                "Суп", self.cat.id,
                [{"id": self.ing1.id, "quantity": 1, "unit": "кг"}],
                [{"title": "Варить", "description": "Варить 20 минут."}],
                [make_test_image("a.png"), make_test_image("b.png")],
                price="-25",
            )
            res_neg = self.client.post(
                "/api/recipes", data=neg_data, HTTP_AUTHORIZATION=f"Bearer {self.token}"
            )
            self.assertEqual(res_neg.status_code, 422)
            self.assertIn("price", res_neg.json()["errors"])

            low_data = build_recipe_multipart_payload(
                "Суп", self.cat.id,
                [{"id": self.ing1.id, "quantity": 1, "unit": "кг"}],
                [{"title": "Варить", "description": "Варить 20 минут."}],
                [make_test_image("a.png"), make_test_image("b.png")],
                price="50",
            )
            res_low = self.client.post(
                "/api/recipes", data=low_data, HTTP_AUTHORIZATION=f"Bearer {self.token}"
            )
            self.assertEqual(res_low.status_code, 422)
            self.assertIn("price", res_low.json()["errors"])
