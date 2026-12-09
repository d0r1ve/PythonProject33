"""Тесты PATCH multipart, Exists-фильтрации по ингредиентам и отдачи SPA ассетов."""

from decimal import Decimal
from pathlib import Path
import tempfile
from django.test import Client, TestCase, override_settings
from django.test.client import BOUNDARY, MULTIPART_CONTENT, encode_multipart
from apps.accounts.services import AccountService
from apps.recipes.models.recipe import Recipe, RecipeIngredient
from apps.recipes.models.taxonomy import Category, Ingredient
from apps.recipes.services.recipe_query import RecipeQueryService
from core.security.jwt_engine import JwtEngine
from tests.helpers import build_recipe_multipart_payload, make_test_image


class MultipartAndRoutingTests(TestCase):
    """Проверяет PATCH multipart, Exists по ингредиентам и MIME-типы dist."""

    def setUp(self) -> None:
        self.client = Client()
        self.user = AccountService.register_user("Шеф", "shef@example.com", "Shef#1")
        self.token = JwtEngine.create_token(self.user.id, self.user.role, self.user.email)
        self.cat, _ = Category.objects.get_or_create(name="Итальянская")
        self.ing1, _ = Ingredient.objects.get_or_create(title="Мука", defaults={"unit": "кг"})
        self.ing2, _ = Ingredient.objects.get_or_create(title="Сыр", defaults={"unit": "кг"})

    def test_patch_multipart_updates_recipe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            created = self.client.post(
                "/api/recipes",
                data=build_recipe_multipart_payload(
                    "Пицца", self.cat.id,
                    [{"id": self.ing1.id, "quantity": 1, "unit": "кг"}],
                    [{"title": "Тесто", "description": "Замесить тесто."}],
                    [make_test_image("a.png"), make_test_image("b.png")],
                ),
                HTTP_AUTHORIZATION=f"Bearer {self.token}",
            )
            rid = created.json()["id"]
            patch_data = build_recipe_multipart_payload(
                "Фокачча", self.cat.id,
                [{"id": self.ing2.id, "quantity": 0.5, "unit": "кг"}],
                [{"title": "Выпечка", "description": "Выпекать 20 минут."}],
            )
            res = self.client.patch(
                f"/api/recipes/{rid}",
                data=encode_multipart(BOUNDARY, patch_data),
                content_type=MULTIPART_CONTENT,
                HTTP_AUTHORIZATION=f"Bearer {self.token}",
            )
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.json()["title"], "Фокачча")

    def test_exists_multi_ingredient_filter_and_spa_mime_types(self) -> None:
        r1 = Recipe.objects.create(
            title="Паста",
            description="Классическая итальянская паста с сыром и нежным сливочным вкусом.",
            cooking_time=20, difficulty="легко", price=Decimal("0.00"),
            category=self.cat, user=self.user,
        )
        RecipeIngredient.objects.create(recipe=r1, ingredient=self.ing1, quantity=1, unit="кг")
        RecipeIngredient.objects.create(recipe=r1, ingredient=self.ing2, quantity=1, unit="кг")
        qs = RecipeQueryService.filter_recipes({}, ingredient_ids=[self.ing1.id, self.ing2.id])
        self.assertEqual(list(qs.values_list("id", flat=True)), [r1.id])
        with tempfile.TemporaryDirectory() as tmp:
            backend_dir = Path(tmp) / "backend"
            dist_assets = Path(tmp) / "source" / "dist" / "assets"
            backend_dir.mkdir(parents=True)
            dist_assets.mkdir(parents=True)
            (Path(tmp) / "source" / "dist" / "index.html").write_text("<html></html>")
            (dist_assets / "app.js").write_text("export default 1;")
            (dist_assets / "app.css").write_text("body{}")
            (dist_assets / "logo.svg").write_text("<svg></svg>")
            (dist_assets / "pic.webp").write_bytes(b"RIFF")
            with override_settings(BASE_DIR=backend_dir):
                for path, expected in [
                    ("/assets/app.js", "application/javascript"),
                    ("/assets/app.css", "text/css"),
                    ("/assets/logo.svg", "image/svg+xml"),
                    ("/assets/pic.webp", "image/webp"),
                ]:
                    resp = self.client.get(path)
                    self.assertEqual(resp.status_code, 200)
                    self.assertIn(expected, resp["Content-Type"])
                    resp.close()
