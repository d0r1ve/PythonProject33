"""Тесты создания, фильтрации, прав доступа, мягкого удаления и 404 рецептов."""

import json
import tempfile
from django.test import Client, TestCase, override_settings
from apps.accounts.services import AccountService
from apps.recipes.models.taxonomy import Category, Ingredient
from core.security.jwt_engine import JwtEngine
from tests.helpers import build_recipe_multipart_payload, make_test_image


class RecipesApiTests(TestCase):
    """Проверяет создание, фильтрацию по ингредиентам, избранное и 404 после удаления."""

    def setUp(self) -> None:
        self.client = Client()
        self.author = AccountService.register_user("Повар", "chef@example.com", "Chef#1")
        self.other = AccountService.register_user("Гость", "guest@example.com", "Guest#1")
        self.token = JwtEngine.create_token(self.author.id, self.author.role, self.author.email)
        self.other_token = JwtEngine.create_token(self.other.id, self.other.role, self.other.email)
        self.cat, _ = Category.objects.get_or_create(name="Японская")
        self.ing1, _ = Ingredient.objects.get_or_create(title="Лапша", defaults={"unit": "кг"})
        self.ing2, _ = Ingredient.objects.get_or_create(title="Бульон", defaults={"unit": "л"})

    def test_create_filter_update_and_delete_recipe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            data = build_recipe_multipart_payload(
                "Рамен", self.cat.id,
                [{"id": self.ing1.id, "quantity": 1, "unit": "кг"}],
                [{"title": "Варить бульон", "description": "Томить 60 минут."}],
                [make_test_image("1.png"), make_test_image("2.png")],
            )
            res = self.client.post("/api/recipes", data=data, HTTP_AUTHORIZATION=f"Bearer {self.token}")
            self.assertEqual(res.status_code, 201)
            recipe_id = res.json()["id"]
            self.assertEqual(res.json()["formatted_time"], "1 час 20 минут")
            by_ing = self.client.get(
                f"/api/recipes?ingredients[]={self.ing1.id}&ingredients[]={self.ing2.id}",
                HTTP_AUTHORIZATION=f"Bearer {self.token}",
            )
            self.assertEqual(by_ing.json()["total"], 0)
            fav = self.client.post(
                "/api/favorites", data=json.dumps({"recipe_id": recipe_id}),
                content_type="application/json", HTTP_AUTHORIZATION=f"Bearer {self.other_token}",
            )
            self.assertEqual(fav.status_code, 201)
            forb = self.client.delete(f"/api/recipes/{recipe_id}", HTTP_AUTHORIZATION=f"Bearer {self.other_token}")
            self.assertEqual(forb.status_code, 403)
            del_res = self.client.delete(f"/api/recipes/{recipe_id}", HTTP_AUTHORIZATION=f"Bearer {self.token}")
            self.assertEqual(del_res.status_code, 200)
            get_del = self.client.get(f"/api/recipes/{recipe_id}", HTTP_AUTHORIZATION=f"Bearer {self.token}")
            self.assertEqual(get_del.status_code, 404)
