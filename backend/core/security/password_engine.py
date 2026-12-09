"""Движок безопасного хеширования паролей на базе нативного bcrypt."""

import bcrypt


class SecurityEngine:
    """Инкапсулирует операции хеширования и проверки паролей без passlib."""

    MAX_BCRYPT_BYTES = 72

    @classmethod
    def _prepare_bytes(cls, raw_password: str) -> bytes:
        """Кодирует пароль в UTF-8 и обрезает до первых 72 байт для bcrypt."""
        return raw_password.encode("utf-8")[: cls.MAX_BCRYPT_BYTES]

    @classmethod
    def hash_password(cls, raw_password: str) -> str:
        """Генерирует bcrypt-хеш для переданного пароля."""
        secret = cls._prepare_bytes(raw_password)
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(secret, salt).decode("utf-8")

    @classmethod
    def verify_password(cls, raw_password: str, hashed_password: str) -> bool:
        """Проверяет соответствие открытого пароля сохранённому bcrypt-хешу."""
        if not raw_password or not hashed_password:
            return False
        secret = cls._prepare_bytes(raw_password)
        try:
            return bcrypt.checkpw(secret, hashed_password.encode("utf-8"))
        except (ValueError, TypeError):
            return False
