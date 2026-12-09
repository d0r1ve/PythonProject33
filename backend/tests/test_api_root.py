"""Тесты базового маршрута /api, /api/ и возврата JSON 404 для неизвестных путей."""

from django.test import Client, TestCase


class ApiRootAndNotFoundTests(TestCase):
    """Проверяет доступность корневого API и строгий формат ответов в JSON."""

    def setUp(self) -> None:
        self.client = Client()

    def test_api_root_without_slash_returns_200_json(self) -> None:
        res = self.client.get("/api")
        self.assertEqual(res.status_code, 200)
        self.assertIn("application/json", res["Content-Type"])
        data = res.json()
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["service"], "Кухни мира REST API")
        self.assertIn("endpoints", data)
        self.assertIn("public", data["endpoints"])
        self.assertIn("protected", data["endpoints"])

    def test_api_root_with_slash_returns_200_json(self) -> None:
        res = self.client.get("/api/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("application/json", res["Content-Type"])
        data = res.json()
        self.assertEqual(data["status"], "ok")
        self.assertIn("endpoints", data)

    def test_unknown_api_routes_return_json_404(self) -> None:
        for path in ("/api/unknown-endpoint", "/api/not-existing/nested/", "/api/v2/items"):
            res = self.client.get(path)
            self.assertEqual(res.status_code, 404)
            self.assertIn("application/json", res["Content-Type"])
            self.assertEqual(res.json(), {"message": "Not found"})

    def test_unknown_api_post_returns_json_404_without_csrf_error(self) -> None:
        res = self.client.post("/api/unsupported-action", data={"x": 1})
        self.assertEqual(res.status_code, 404)
        self.assertIn("application/json", res["Content-Type"])
        self.assertEqual(res.json(), {"message": "Not found"})
