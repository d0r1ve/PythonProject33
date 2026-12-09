"""Единые конструкторы JSON-ответов API согласно контракту статусов."""

from typing import Any
from django.http import JsonResponse


def ok_json(data: Any, status: int = 200) -> JsonResponse:
    """Возвращает успешный JSON-ответ с нужным кодом статуса."""
    return JsonResponse(data, status=status, safe=not isinstance(data, list))


def message_json(message: str, status: int) -> JsonResponse:
    """Возвращает стандартный ответ с полем message."""
    return JsonResponse({"message": message}, status=status)


def unauthenticated_json() -> JsonResponse:
    """Возвращает ответ 401 для неавторизованных запросов."""
    return message_json("Unauthenticated", 401)


def forbidden_json() -> JsonResponse:
    """Возвращает ответ 403 при недостаточных правах."""
    return message_json("Forbidden for you", 403)


def validation_error_json(errors: dict[str, list[str]]) -> JsonResponse:
    """Возвращает ответ 422 Invalid fields с детализацией по полям."""
    return JsonResponse({"message": "Invalid fields", "errors": errors}, status=422)
