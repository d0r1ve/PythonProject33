"""Сервис управления избранными рецептами пользователя."""

from apps.accounts.models import User
from apps.recipes.models.favorite import Favorite
from apps.recipes.models.recipe import Recipe


class FavoriteAlreadyExistsError(Exception):
    """Исключение при повторном добавлении рецепта в избранное."""


class FavoriteService:
    """Добавляет, выводит и удаляет рецепты из избранного."""

    @staticmethod
    def add_favorite(user: User, recipe: Recipe) -> Favorite:
        """Добавляет активный рецепт в избранное пользователя."""
        if Favorite.objects.filter(user=user, recipe=recipe).exists():
            raise FavoriteAlreadyExistsError("Рецепт уже находится в избранном.")
        return Favorite.objects.create(user=user, recipe=recipe)

    @staticmethod
    def remove_favorite(user: User, recipe_id: int) -> bool:
        """Удаляет рецепт из избранного; возвращает False, если записи не было."""
        deleted_count, _ = Favorite.objects.filter(user=user, recipe_id=recipe_id).delete()
        return deleted_count > 0

    @staticmethod
    def list_favorite_recipes(user: User) -> list[Recipe]:
        """Возвращает активные избранные рецепты пользователя."""
        favs = (
            Favorite.objects.filter(user=user, recipe__deleted_at__isnull=True)
            .select_related("recipe__category", "recipe__user")
            .prefetch_related("recipe__images")
            .order_by("-created_at")
        )
        return [fav.recipe for fav in favs]
