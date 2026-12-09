"""Конфигурация приложения административной панели."""

from django.apps import AppConfig
from core.compat.django_py314 import patch_base_context_for_py314


class AdminPanelConfig(AppConfig):
    """Регистрирует админ-панель и применяет патч совместимости для Python 3.14+."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.admin_panel"

    def ready(self) -> None:
        """Инициализирует совместимость контекста шаблонов на Python 3.14+."""
        patch_base_context_for_py314()
