"""Идемпотентная команда наполнения пустой базы стартовыми демо-рецептами."""

from typing import Any
from django.core.management.base import BaseCommand
from apps.accounts.models import User
from apps.recipes.management.commands.demo_image_factory import make_demo_image
from apps.recipes.management.commands.demo_seed_data import DEMO_RECIPES
from apps.recipes.models.recipe import Recipe
from apps.recipes.models.taxonomy import Category, Ingredient
from apps.recipes.services.recipe_media_sync import RecipeMediaSyncService
from apps.recipes.services.recipe_mutation import RecipeMutationService
from core.security.password_engine import SecurityEngine


class Command(BaseCommand):
    """Создаёт тестового пользователя и стартовые рецепты при пустой таблице recipes."""

    help = "Добавляет стартовые демо-рецепты, если в базе ещё нет рецептов"

    def handle(self, *args: object, **options: object) -> None:
        """Проверяет отсутствие рецептов и создаёт демо-набор с фото и водяным знаком."""
        if Recipe.objects.exists():
            self.stdout.write("Рецепты уже присутствуют в базе — seed_demo пропущен.")
            return

        demo_user, _ = User.objects.get_or_create(
            email="demo@champ2026.lan",
            defaults={
                "name": "Шеф Демо",
                "password": SecurityEngine.hash_password("Demo#2026"),
                "role": User.ROLE_USER,
            },
        )
        media_sync = RecipeMediaSyncService()
        mutation = RecipeMutationService(media_sync)

        for idx, spec in enumerate(DEMO_RECIPES):
            self._create_demo_recipe(demo_user, idx, spec, media_sync, mutation)

        self.stdout.write(
            self.style.SUCCESS(f"Создано стартовых демо-рецептов: {len(DEMO_RECIPES)}.")
        )

    @staticmethod
    def _create_demo_recipe(
        author: User,
        recipe_idx: int,
        spec: dict[str, Any],
        media_sync: RecipeMediaSyncService,
        mutation: RecipeMutationService,
    ) -> None:
        """Создаёт один демо-рецепт с категорией, ингредиентами, шагами и 2 фото."""
        category, _ = Category.objects.get_or_create(name=spec["category"])
        ingredients_data: list[dict[str, Any]] = []
        for title, unit, qty in spec["ingredients"]:
            ing, _ = Ingredient.objects.get_or_create(title=title, defaults={"unit": unit})
            ingredients_data.append({"ingredient_id": ing.id, "quantity": qty, "unit": unit})

        steps_data = [
            {"title": s["title"], "description": s["description"], "order": pos + 1}
            for pos, s in enumerate(spec["steps"])
        ]
        raw_files = [
            make_demo_image(f"demo_{recipe_idx}_{photo_idx}.png", bg, accent)
            for photo_idx, (bg, accent) in enumerate(spec["colors"])
        ]
        validated_files = media_sync.validate_files(raw_files)
        cleaned_fields = {
            "title": spec["title"],
            "description": spec["description"],
            "cooking_time": spec["cooking_time"],
            "difficulty": spec["difficulty"],
            "price": spec["price"],
            "category_id": category.id,
        }
        mutation.create_recipe(
            author=author,
            cleaned_fields=cleaned_fields,
            ingredients_data=ingredients_data,
            steps_data=steps_data,
            validated_files=validated_files,
            default_choice="new:0",
        )
