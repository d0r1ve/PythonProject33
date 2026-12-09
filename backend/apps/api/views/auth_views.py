"""Эндпоинты регистрации, входа по Bearer-токену и профиля /api/me."""

from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from apps.accounts.services import AccountService
from apps.accounts.validators import validate_login_payload, validate_registration_payload
from apps.api.decorators import require_user_bearer
from core.http.json_responses import message_json, ok_json, validation_error_json
from core.http.multipart_parser import parse_json_body


@csrf_exempt
@require_POST
def register_view(request: HttpRequest) -> HttpResponse:
    """Публичная регистрация пользователя: возвращает 201 {"success": true}."""
    data = parse_json_body(request)
    errors = validate_registration_payload(data)
    if errors:
        return validation_error_json(errors)
    AccountService.register_user(
        name=str(data["name"]),
        email=str(data["email"]),
        raw_password=str(data["password"]),
    )
    return ok_json({"success": True}, status=201)


@csrf_exempt
@require_POST
def auth_view(request: HttpRequest) -> HttpResponse:
    """Публичный вход: возвращает Bearer-токен, 422 Invalid credentials или 403 админу."""
    data = parse_json_body(request)
    errors = validate_login_payload(data)
    if errors:
        return validation_error_json(errors)
    outcome = AccountService.authenticate_api_user(
        email=str(data["email"]),
        raw_password=str(data["password"]),
    )
    if not outcome.ok:
        return message_json(outcome.message, status=outcome.status)
    return ok_json({"token": outcome.token}, status=200)


@csrf_exempt
@require_GET
@require_user_bearer
def me_view(request: HttpRequest) -> HttpResponse:
    """Возвращает профиль текущего пользователя для проверки авторства в SPA."""
    user = request.api_user  # type: ignore[attr-defined]
    return ok_json({"id": user.id, "name": user.name, "email": user.email, "role": user.role})
