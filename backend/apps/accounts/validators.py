"""Серверная валидация регистрации и аутентификации пользователей."""

import re
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from apps.accounts.models import User

PASSWORD_ALLOWED_RE = re.compile(r"^[A-Za-z0-9#_\-$]+$")
HAS_LOWER_RE = re.compile(r"[a-z]")
HAS_UPPER_RE = re.compile(r"[A-Z]")
HAS_SPECIAL_RE = re.compile(r"[#_\-$]")


def validate_registration_payload(data: dict[str, object]) -> dict[str, list[str]]:
    """Проверяет name, уникальный email и пароль (5+, латиница, a-z, A-Z, #_- $)."""
    errors: dict[str, list[str]] = {}
    name = str(data.get("name") or "").strip()
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    if not name or len(name) > 150:
        errors.setdefault("name", []).append("Имя обязательно и не должно превышать 150 символов.")
    if not email:
        errors.setdefault("email", []).append("Email обязателен для заполнения.")
    else:
        try:
            validate_email(email)
            if User.objects.filter(email=email).exists():
                errors.setdefault("email", []).append("Пользователь с таким email уже существует.")
        except ValidationError:
            errors.setdefault("email", []).append("Укажите корректный email.")
    _validate_password_rules(password, errors)
    return errors


def _validate_password_rules(password: str, errors: dict[str, list[str]]) -> None:
    """Проверяет сложность пароля согласно регламенту."""
    if len(password) < 5:
        errors.setdefault("password", []).append("Пароль должен содержать минимум 5 символов.")
        return
    if not PASSWORD_ALLOWED_RE.match(password):
        errors.setdefault("password", []).append("Допустимы только латинские буквы, цифры и #, _, -, $.")
    if not HAS_LOWER_RE.search(password):
        errors.setdefault("password", []).append("Нужна хотя бы одна строчная латинская буква.")
    if not HAS_UPPER_RE.search(password):
        errors.setdefault("password", []).append("Нужна хотя бы одна прописная латинская буква.")
    if not HAS_SPECIAL_RE.search(password):
        errors.setdefault("password", []).append("Нужен хотя бы один спецсимвол из набора: #, _, -, $.")


def validate_login_payload(data: dict[str, object]) -> dict[str, list[str]]:
    """Проверяет обязательность email и password при входе."""
    errors: dict[str, list[str]] = {}
    if not str(data.get("email") or "").strip():
        errors.setdefault("email", []).append("Введите email.")
    if not str(data.get("password") or ""):
        errors.setdefault("password", []).append("Введите пароль.")
    return errors
