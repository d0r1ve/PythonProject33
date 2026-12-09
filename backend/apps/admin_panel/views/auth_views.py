"""Вход, выход и перенаправление корня админ-панели."""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from apps.accounts.services import AccountService
from apps.accounts.validators import validate_login_payload
from apps.admin_panel.decorators import SESSION_ADMIN_KEY, get_session_admin


def admin_index_view(request: HttpRequest) -> HttpResponse:
    """Перенаправляет авторизованного админа в рецепты, остальных — на форму входа."""
    if get_session_admin(request):
        return redirect("admin_recipes")
    return redirect("admin_login")


def admin_login_view(request: HttpRequest) -> HttpResponse:
    """Отображает и обрабатывает форму входа администратора с серверной валидацией."""
    if get_session_admin(request):
        return redirect("admin_recipes")
    errors: dict[str, list[str]] = {}
    auth_error = ""
    email_val = ""
    if request.method == "POST":
        email_val = request.POST.get("email", "").strip()
        password_val = request.POST.get("password", "")
        errors = validate_login_payload({"email": email_val, "password": password_val})
        if not errors:
            outcome = AccountService.authenticate_admin_session(email_val, password_val)
            if outcome.ok and outcome.user:
                request.session[SESSION_ADMIN_KEY] = outcome.user.id
                return redirect("admin_recipes")
            auth_error = outcome.message
    return render(
        request,
        "admin_panel/login.html",
        {"email": email_val, "errors": errors, "auth_error": auth_error, "page_title": "Вход"},
    )


@require_POST
def admin_logout_view(request: HttpRequest) -> HttpResponse:
    """Завершает сессию администратора."""
    request.session.pop(SESSION_ADMIN_KEY, None)
    return redirect("admin_login")
