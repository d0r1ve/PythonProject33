"""Публикация событий о новых рецептах в Channel Layer."""

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from apps.recipes.ws.consumers import RECIPES_GROUP_NAME


def broadcast_recipe_created(recipe_id: int, title: str) -> None:
    """Рассылает всем подключённым WebSocket-клиентам событие создания рецепта."""
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return
    try:
        async_to_sync(channel_layer.group_send)(
            RECIPES_GROUP_NAME,
            {"type": "recipe_created", "id": recipe_id, "title": title},
        )
    except RuntimeError:
        pass
