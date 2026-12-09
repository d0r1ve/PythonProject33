"""WebSocket consumer для рассылки уведомлений о создании новых рецептов."""

from channels.generic.websocket import AsyncJsonWebsocketConsumer

RECIPES_GROUP_NAME = "recipes_notifications"


class RecipeNotificationConsumer(AsyncJsonWebsocketConsumer):
    """Подключает клиентов главной страницы к группе уведомлений рецептов."""

    async def connect(self) -> None:
        """Добавляет клиента в общую группу рассылки рецептов."""
        await self.channel_layer.group_add(RECIPES_GROUP_NAME, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code: int) -> None:
        """Удаляет клиента из группы рассылки при закрытии сокета."""
        await self.channel_layer.group_discard(RECIPES_GROUP_NAME, self.channel_name)

    async def recipe_created(self, event: dict[str, object]) -> None:
        """Отправляет JSON-уведомление с id и названием созданного рецепта."""
        await self.send_json({
            "type": "recipe_created",
            "id": event["id"],
            "title": event["title"],
        })
