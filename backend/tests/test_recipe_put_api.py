"""Тесты полного цикла PUT /api/recipes/{id} с multipart/form-data и очисткой медиа."""

from pathlib import Path
import json
import tempfile
from django.test import Client, TestCase, override_settings
from django.test.client import BOUNDARY, MULTIPART_CONTENT, encode_multipart
from apps.accounts.services import AccountService
from apps.recipes.models.recipe import RecipeImage
from apps.recipes.models.taxonomy import Category, Ingredient
from core.security.jwt_engine import JwtEngine
from tests.helpers import build_recipe_multipart_payload, make_test_image


class RecipePutApiTests(TestCase):
    """Проверяет PUT multipart, обновление водяного знака, очистку файлов и сохранение флагов."""

    def setUp(self) -> None:
        self.client = Client()
        self.author = AccountService.register_user("Повар", "chef@example.com", "Chef#1")
        self.token = JwtEngine.create_token(self.author.id, self.author.role, self.author.email)
        self.cat, _ = Category.objects.get_or_create(name="Японская")
        self.ing1, _ = Ingredient.objects.get_or_create(title="Лапша", defaults={"unit": "кг"})
        self.ing2, _ = Ingredient.objects.get_or_create(title="Бульон", defaults={"unit": "л"})

    def test_put_multipart_updates_watermark_media_and_favorite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            created = self.client.post(
                "/api/recipes",
                data=build_recipe_multipart_payload(
                    "Рамен", self.cat.id,
                    [{"id": self.ing1.id, "quantity": 1, "unit": "кг"}],
                    [{"title": "Шаг 1", "description": "Подготовить бульон."}],
                    [make_test_image("1.png"), make_test_image("2.png")],
                ),
                HTTP_AUTHORIZATION=f"Bearer {self.token}",
            )
            recipe_id = created.json()["id"]
            self.client.post(
                "/api/favorites", data=json.dumps({"recipe_id": recipe_id}),
                content_type="application/json", HTTP_AUTHORIZATION=f"Bearer {self.token}",
            )
            imgs = list(RecipeImage.objects.filter(recipe_id=recipe_id).order_by("id"))
            kept_img, del_img = imgs[0], imgs[1]
            old_kept_paths = (kept_img.path, kept_img.thumbnail)
            old_del_paths = (del_img.original_path, del_img.path, del_img.thumbnail)
            put_payload = build_recipe_multipart_payload(
                "Удон", self.cat.id,
                [{"id": self.ing2.id, "quantity": 2, "unit": "л"}],
                [{"title": "Подача", "description": "Подавать горячим с зеленью."}],
                [make_test_image("3.png")],
                delete_image_ids=[del_img.id],
                default_image_choice="new:0",
            )
            res = self.client.put(
                f"/api/recipes/{recipe_id}",
                data=encode_multipart(BOUNDARY, put_payload),
                content_type=MULTIPART_CONTENT,
                HTTP_AUTHORIZATION=f"Bearer {self.token}",
            )
            self.assertEqual(res.status_code, 200)
            body = res.json()
            self.assertEqual(body["title"], "Удон")
            self.assertTrue(body["is_favorite"])
            self.assertEqual(len(body["images"]), 2)
            self.assertEqual(body["ingredients"][0]["id"], self.ing2.id)
            self.assertEqual(body["steps"][0]["title"], "Подача")
            kept_img.refresh_from_db()
            self.assertNotEqual(kept_img.path, old_kept_paths[0])
            self.assertNotEqual(kept_img.thumbnail, old_kept_paths[1])
            for rel in old_kept_paths + old_del_paths:
                self.assertFalse((Path(tmp) / rel).exists())
            self.assertTrue((Path(tmp) / kept_img.path).is_file())
            self.assertTrue((Path(tmp) / kept_img.thumbnail).is_file())
