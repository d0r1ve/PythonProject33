"""Адаптер хешера Django поверх нативного SecurityEngine."""

from django.contrib.auth.hashers import BasePasswordHasher
from core.security.password_engine import SecurityEngine


class BcryptDirectHasher(BasePasswordHasher):
    """Адаптер для интеграции нативного bcrypt в подсистему Django."""

    algorithm = "bcrypt_direct"

    def encode(self, password: str, salt: str) -> str:
        """Создаёт строку хеша с префиксом алгоритма для Django."""
        raw_hash = SecurityEngine.hash_password(password)
        return f"{self.algorithm}${raw_hash}"

    def verify(self, password: str, encoded: str) -> bool:
        """Проверяет пароль с поддержкой сырого и префиксированного хеша."""
        raw_hash = encoded.split("$", 1)[1] if encoded.startswith(f"{self.algorithm}$") else encoded
        return SecurityEngine.verify_password(password, raw_hash)

    def safe_summary(self, encoded: str) -> dict[str, str]:
        """Возвращает маскированное представление хеша для отладки."""
        return {"algorithm": self.algorithm, "hash": f"{encoded[:14]}..."}

    def salt(self) -> str:
        """Возвращает фиктивную соль, так как bcrypt генерирует соль внутри."""
        return "native"
