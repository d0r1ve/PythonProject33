"""Декораторы Bearer-авторизации для маршрутов REST API."""

from functools import wraps
from typing import Callable
from django.http import HttpRequest, HttpResponse
from apps.accounts.models import User
from core.http.json_responses import forbidden_json, unauthenticated_json
from core.security.jwt_engine import JwtEngine


def require_user_bearer(view_func: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    """Проверяет Authorization: Bearer {token} и строго требует роль user."""

    @wraps(view_func)
    def wrapper(request: HttpRequest, *args: object, **kwargs: object) -> HttpResponse:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return unauthenticated_json()
        token = auth_header.split(" ", 1)[1].strip()
        payload = JwtEngine.decode_token(token)
        if not payload:
            return unauthenticated_json()
        user_id = str(payload.get("sub") or "")
        user = User.objects.filter(id=int(user_id)).first() if user_id.isdigit() else None
        if not user:
            return unauthenticated_json()
        if user.role != User.ROLE_USER:
            return forbidden_json()
        request.api_user = user  # type: ignore[attr-defined]
        return view_func(request, *args, **kwargs)

    return wrapper
