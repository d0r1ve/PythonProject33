"""Конфигурация приложения orders."""

from django.apps import AppConfig


class OrdersConfig(AppConfig):
    """Регистрирует модуль покупок и шагов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.orders"
