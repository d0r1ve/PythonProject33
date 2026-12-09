"""Маршрутизация WebSocket-соединений для уведомлений о рецептах."""

from django.urls import re_path
from apps.recipes.ws.consumers import RecipeNotificationConsumer

websocket_urlpatterns = [
    re_path(r"^ws/recipes/?$", RecipeNotificationConsumer.as_asgi()),
]
