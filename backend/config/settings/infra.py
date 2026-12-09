"""Конфигурация подключений БД и Channel Layer из переменных окружения."""

import os
from pathlib import Path
from typing import Any


def build_databases(base_dir: Path) -> dict[str, dict[str, Any]]:
    """Выбирает тестовую SQLite, локальную SQLite (USE_SQLITE=1) или MySQL."""
    if os.getenv("USE_SQLITE_FOR_TESTS") == "1":
        return {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            }
        }
    if os.getenv("USE_SQLITE") == "1":
        return {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": base_dir / "db.sqlite3",
            }
        }
    return {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.getenv("DB_NAME", "world_cuisines"),
            "USER": os.getenv("DB_USER", "root"),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "3306"),
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }


def build_channel_layers() -> dict[str, dict[str, Any]]:
    """Выбирает RedisChannelLayer при заданном REDIS_URL или InMemory."""
    redis_url = os.getenv("REDIS_URL", "").strip()
    if redis_url:
        return {
            "default": {
                "BACKEND": "channels_redis.core.RedisChannelLayer",
                "CONFIG": {"hosts": [redis_url]},
            }
        }
    return {
        "default": {
            "BACKEND": "channels.layers.InMemoryChannelLayer",
        }
    }
