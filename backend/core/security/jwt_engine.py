"""Сервис генерации и строгой валидации JWT Bearer-токенов."""

from datetime import datetime, timedelta, timezone
from typing import Any
from django.conf import settings
from jose import JWTError, jwt


class JwtEngine:
    """Управляет выпуском и декодированием HS256 JWT для API пользователей."""

    @staticmethod
    def create_token(user_id: int, role: str, email: str) -> str:
        """Создаёт подписанный JWT-токен с ограниченным сроком жизни."""
        now = datetime.now(timezone.utc)
        expires = now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
        payload: dict[str, Any] = {
            "sub": str(user_id),
            "role": role,
            "email": email,
            "iat": int(now.timestamp()),
            "exp": int(expires.timestamp()),
        }
        return jwt.encode(
            payload,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM,
        )

    @staticmethod
    def decode_token(token: str) -> dict[str, Any] | None:
        """Проверяет подпись HS256 и срок действия токена, возвращая claims."""
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
            )
        except JWTError:
            return None
        if not isinstance(payload, dict) or "sub" not in payload:
            return None
        return payload
