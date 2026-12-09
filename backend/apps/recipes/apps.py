"""Конфигурация приложения recipes."""

from django.apps import AppConfig


class RecipesConfig(AppConfig):
    """Регистрирует домен рецептов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.recipes"
