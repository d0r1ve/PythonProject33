"""Бизнес-логика регистрации, входа в API и авторизации в админ-панель."""

from dataclasses import dataclass
from django.conf import settings
from apps.accounts.models import User
from core.security.jwt_engine import JwtEngine
from core.security.password_engine import SecurityEngine


@dataclass(frozen=True)
class AuthOutcome:
    """Результат попытки аутентификации пользователя или администратора."""

    ok: bool
    status: int
    token: str | None = None
    user: User | None = None
    message: str = ""


class AccountService:
    """Сервис создания учётных записей и проверки прав доступа."""

    @staticmethod
    def register_user(name: str, email: str, raw_password: str) -> User:
        """Создаёт нового пользователя с ролью user и bcrypt-хешем пароля."""
        return User.objects.create(
            name=name.strip(),
            email=email.strip().lower(),
            password=SecurityEngine.hash_password(raw_password),
            role=User.ROLE_USER,
        )

    @staticmethod
    def authenticate_api_user(email: str, raw_password: str) -> AuthOutcome:
        """Выдаёт JWT-токен пользователю API с учётом запрета для роли admin."""
        user = User.objects.filter(email=email.strip().lower()).first()
        if not user or not SecurityEngine.verify_password(raw_password, user.password):
            return AuthOutcome(ok=False, status=422, message="Invalid credentials")
        if user.role == User.ROLE_ADMIN and settings.API_FORBID_ADMIN_AUTH:
            return AuthOutcome(ok=False, status=403, message="Forbidden for you")
        token = JwtEngine.create_token(user.id, user.role, user.email)
        return AuthOutcome(ok=True, status=200, token=token, user=user)

    @staticmethod
    def authenticate_admin_session(email: str, raw_password: str) -> AuthOutcome:
        """Проверяет учётные данные для входа в серверную панель /admin."""
        user = User.objects.filter(email=email.strip().lower()).first()
        if not user or not SecurityEngine.verify_password(raw_password, user.password):
            return AuthOutcome(ok=False, status=422, message="Неправильный логин или пароль")
        if user.role != User.ROLE_ADMIN:
            return AuthOutcome(
                ok=False,
                status=403,
                message="Доступ в панель разрешён только администратору",
            )
        return AuthOutcome(ok=True, status=200, user=user)
