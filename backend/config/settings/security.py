"""Настройки безопасности, паролей, JWT и политик доступа к API."""

import os


def build_security_settings(base_secret: str) -> dict[str, object]:
    """Формирует словарь параметров безопасности из окружения."""
    forbid_admin = (
        os.getenv("API_FORBID_ADMIN_AUTH", "True").lower() == "true"
    )
    return {
        "JWT_SECRET_KEY": os.getenv("JWT_SECRET_KEY", base_secret),
        "JWT_ALGORITHM": "HS256",
        "JWT_EXPIRE_MINUTES": int(os.getenv("JWT_EXPIRE_MINUTES", "1440")),
        "API_FORBID_ADMIN_AUTH": forbid_admin,
        "PASSWORD_HASHERS": [
            "core.security.django_hasher.BcryptDirectHasher",
        ],
    }
