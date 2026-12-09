"""Обработчики корневого статуса API и универсального JSON 404 для /api/*."""

from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from core.http.json_responses import message_json, ok_json


@csrf_exempt
def api_root_view(request: HttpRequest) -> HttpResponse:
    """Возвращает статус доступности API и каталог основных эндпоинтов."""
    return ok_json({
        "status": "ok",
        "service": "Кухни мира REST API",
        "version": "1.0.0",
        "endpoints": {
            "public": [
                {"method": "GET", "path": "/api", "description": "Справка и статус API"},
                {"method": "POST", "path": "/api/register", "description": "Регистрация"},
                {"method": "POST", "path": "/api/auth", "description": "Авторизация"},
                {"method": "POST", "path": "/api/webhook", "description": "Платёжный вебхук"},
            ],
            "protected": [
                {"method": "GET", "path": "/api/me", "description": "Текущий профиль"},
                {"method": "GET", "path": "/api/categories", "description": "Категории"},
                {"method": "GET", "path": "/api/ingredients", "description": "Ингредиенты"},
                {"method": "GET, POST", "path": "/api/recipes", "description": "Рецепты"},
                {"method": "GET, PUT, PATCH, DELETE", "path": "/api/recipes/{id}", "description": "Рецепт"},
                {"method": "GET, POST", "path": "/api/favorites", "description": "Избранное"},
                {"method": "DELETE", "path": "/api/favorites/{id}", "description": "Удаление избранного"},
                {"method": "POST", "path": "/api/purchase", "description": "Оформление покупки"},
                {"method": "GET", "path": "/api/purchases", "description": "Список покупок"},
                {"method": "GET", "path": "/api/purchase/{id}", "description": "Детали покупки"},
                {"method": "GET", "path": "/api/purchase/{id}/progress", "description": "Прогресс шагов"},
                {"method": "POST", "path": "/api/steps/{id}/complete", "description": "Отметка шага"},
            ],
        },
    })


@csrf_exempt
def api_not_found_view(request: HttpRequest) -> HttpResponse:
    """Возвращает машиночитаемый JSON 404 для любых неизвестных маршрутов /api/*."""
    return message_json("Not found", 404)
