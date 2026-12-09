"""Тесты регистрации, входа, ролевого доступа и кодов 401/403/422."""

import json
from django.test import Client, TestCase
from apps.accounts.models import User
from apps.accounts.services import AccountService


class AuthApiTests(TestCase):
    """Проверяет контракты /api/register, /api/auth и защиту Bearer-маршрутов."""

    def setUp(self) -> None:
        self.client = Client()
        self.user = AccountService.register_user("Иван", "ivan@example.com", "Pass#1")

    def test_register_validation_and_success(self) -> None:
        bad = self.client.post(
            "/api/register",
            data=json.dumps({"email": "bad", "name": "", "password": "123"}),
            content_type="application/json",
        )
        self.assertEqual(bad.status_code, 422)
        self.assertIn("errors", bad.json())
        ok = self.client.post(
            "/api/register",
            data=json.dumps({"email": "new@example.com", "name": "Анна", "password": "Abcd#"}),
            content_type="application/json",
        )
        self.assertEqual(ok.status_code, 201)
        self.assertEqual(ok.json(), {"success": True})

    def test_auth_admin_forbidden_and_user_token_works(self) -> None:
        admin_res = self.client.post(
            "/api/auth",
            data=json.dumps({"email": "admin@champ2026.lan", "password": "champ2026"}),
            content_type="application/json",
        )
        self.assertEqual(admin_res.status_code, 403)
        wrong = self.client.post(
            "/api/auth",
            data=json.dumps({"email": "ivan@example.com", "password": "wrong"}),
            content_type="application/json",
        )
        self.assertEqual(wrong.status_code, 422)
        self.assertEqual(wrong.json()["message"], "Invalid credentials")
        ok = self.client.post(
            "/api/auth",
            data=json.dumps({"email": "ivan@example.com", "password": "Pass#1"}),
            content_type="application/json",
        )
        self.assertEqual(ok.status_code, 200)
        token = ok.json()["token"]
        self.assertEqual(self.client.get("/api/recipes").status_code, 401)
        authed = self.client.get("/api/recipes", HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(authed.status_code, 200)
