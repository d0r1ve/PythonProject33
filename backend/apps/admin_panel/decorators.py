"""Декоратор защиты маршрутов админ-панели сессионной авторизацией."""

from functools import wraps
from typing import Callable
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from apps.accounts.models import User

SESSION_ADMIN_KEY = "admin_user_id"


def get_session_admin(request: HttpRequest) -> User | None:
    """Возвращает текущего администратора из сессии или None."""
    user_id = request.session.get(SESSION_ADMIN_KEY)
    if not user_id:
        return None
    return User.objects.filter(id=user_id, role=User.ROLE_ADMIN).first()


def require_admin_session(view_func: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    """Разрешает доступ только авторизованному пользователю с ролью admin."""

    @wraps(view_func)
    def wrapper(request: HttpRequest, *args: object, **kwargs: object) -> HttpResponse:
        admin_user = get_session_admin(request)
        if not admin_user:
            request.session.pop(SESSION_ADMIN_KEY, None)
            return redirect("admin_login")
        request.admin_user = admin_user  # type: ignore[attr-defined]
        return view_func(request, *args, **kwargs)

    return wrapper
