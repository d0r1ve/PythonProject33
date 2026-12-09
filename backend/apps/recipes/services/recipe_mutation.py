"""Сервис создания, редактирования, мягкого и физического удаления рецептов."""

from typing import Any
from django.core.files.uploadedfile import UploadedFile
from django.db import transaction
from django.utils import timezone
from apps.accounts.models import User
from apps.recipes.models.recipe import Recipe, RecipeIngredient, Step
from apps.recipes.services.recipe_media_sync import RecipeMediaSyncService
from apps.recipes.ws.broadcaster import broadcast_recipe_created


class RecipeMutationService:
    """Координирует транзакционные изменения рецептов, связей и медиа."""

    def __init__(self, media_sync: RecipeMediaSyncService | None = None) -> None:
        self.media_sync = media_sync or RecipeMediaSyncService()

    def create_recipe(
        self,
        author: User,
        cleaned_fields: dict[str, Any],
        ingredients_data: list[dict[str, Any]],
        steps_data: list[dict[str, Any]],
        validated_files: list[tuple[UploadedFile, bytes]],
        default_choice: str | None = None,
    ) -> Recipe:
        """Создаёт рецепт, ингредиенты, шаги, фото с водяным знаком и шлёт WS-событие."""
        with transaction.atomic():
            recipe = Recipe.objects.create(user=author, **cleaned_fields)
            self._replace_ingredients(recipe, ingredients_data)
            self._replace_steps(recipe, steps_data)
            self.media_sync.apply_changes(
                recipe, validated_files, [], default_choice or "new:0", False
            )
        broadcast_recipe_created(recipe.id, recipe.title)
        return recipe

    def update_recipe(
        self,
        recipe: Recipe,
        cleaned_fields: dict[str, Any],
        ingredients_data: list[dict[str, Any]],
        steps_data: list[dict[str, Any]],
        validated_files: list[tuple[UploadedFile, bytes]],
        delete_image_ids: list[int],
        default_choice: str | None = None,
    ) -> Recipe:
        """Обновляет поля рецепта, перерисовывает водяной знак при смене title и связи."""
        title_changed = recipe.title != cleaned_fields["title"]
        with transaction.atomic():
            for key, value in cleaned_fields.items():
                setattr(recipe, key, value)
            recipe.save()
            self._replace_ingredients(recipe, ingredients_data)
            self._replace_steps(recipe, steps_data)
            self.media_sync.apply_changes(
                recipe, validated_files, delete_image_ids, default_choice, title_changed
            )
        return recipe

    @staticmethod
    def soft_delete(recipe: Recipe) -> None:
        """Выполняет мягкое удаление рецепта установкой deleted_at."""
        recipe.deleted_at = timezone.now()
        recipe.save(update_fields=["deleted_at"])

    @staticmethod
    def restore(recipe: Recipe) -> None:
        """Восстанавливает мягко удалённый рецепт."""
        recipe.deleted_at = None
        recipe.save(update_fields=["deleted_at"])

    def hard_delete(self, recipe: Recipe) -> None:
        """Окончательно удаляет рецепт из БД и физически стирает все файлы с диска."""
        self.media_sync.delete_all_recipe_files(recipe)
        recipe.delete()

    @staticmethod
    def _replace_ingredients(recipe: Recipe, items: list[dict[str, Any]]) -> None:
        """Полностью обновляет состав ингредиентов рецепта."""
        RecipeIngredient.objects.filter(recipe=recipe).delete()
        objs = [
            RecipeIngredient(
                recipe=recipe,
                ingredient_id=item["ingredient_id"],
                quantity=item["quantity"],
                unit=item["unit"],
            )
            for item in items
        ]
        if objs:
            RecipeIngredient.objects.bulk_create(objs)

    @staticmethod
    def _replace_steps(recipe: Recipe, steps: list[dict[str, Any]]) -> None:
        """Полностью обновляет упорядоченные шаги приготовления."""
        Step.objects.filter(recipe=recipe).delete()
        objs = [
            Step(
                recipe=recipe,
                title=step["title"],
                description=step["description"],
                order=step["order"],
            )
            for step in steps
        ]
        if objs:
            Step.objects.bulk_create(objs)
