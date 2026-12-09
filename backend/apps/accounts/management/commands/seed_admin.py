"""Команда инициализации предустановленного администратора."""

from django.core.management.base import BaseCommand
from apps.accounts.models import User
from core.security.password_engine import SecurityEngine


class Command(BaseCommand):
    """Создаёт или обновляет учётную запись администратора по регламенту."""

    help = "Создаёт предустановленного администратора admin@champ2026.lan"

    def handle(self, *args: object, **options: object) -> None:
        """Идемпотентно добавляет администратора с bcrypt-хешем пароля."""
        hashed = SecurityEngine.hash_password("champ2026")
        user, created = User.objects.get_or_create(
            email="admin@champ2026.lan",
            defaults={
                "name": "Администратор",
                "password": hashed,
                "role": User.ROLE_ADMIN,
            },
        )
        action = "создан" if created else "уже существует"
        self.stdout.write(self.style.SUCCESS(f"Администратор {user.email} {action}."))
