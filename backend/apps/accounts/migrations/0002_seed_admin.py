"""Миграция данных для создания предустановленного администратора."""

from django.db import migrations
from core.security.password_engine import SecurityEngine


def seed_default_admin(apps, schema_editor) -> None:
    """Создаёт администратора admin@champ2026.lan с bcrypt-хешем пароля."""
    user_model = apps.get_model("accounts", "User")
    if not user_model.objects.filter(email="admin@champ2026.lan").exists():
        user_model.objects.create(
            name="Администратор",
            email="admin@champ2026.lan",
            password=SecurityEngine.hash_password("champ2026"),
            role="admin",
        )


def remove_default_admin(apps, schema_editor) -> None:
    """Откатывает сидированного администратора."""
    user_model = apps.get_model("accounts", "User")
    user_model.objects.filter(email="admin@champ2026.lan").delete()


class Migration(migrations.Migration):
    """Регистрирует начального администратора при выполнении migrate."""

    dependencies = [("accounts", "0001_initial")]
    operations = [migrations.RunPython(seed_default_admin, remove_default_admin)]
