"""Сервис CRUD для категорий и ингредиентов."""

from django.db.models.deletion import ProtectedError
from apps.recipes.models.taxonomy import Category, Ingredient


class CategoryHasRecipesError(Exception):
    """Исключение при попытке удалить категорию, в которой есть рецепты."""


class TaxonomyService:
    """Управляет справочниками категорий и ингредиентов."""

    @staticmethod
    def list_categories() -> list[Category]:
        """Возвращает отсортированный список категорий."""
        return list(Category.objects.all().order_by("name"))

    @staticmethod
    def create_category(name: str) -> Category:
        """Создаёт новую категорию."""
        return Category.objects.create(name=name.strip())

    @staticmethod
    def update_category(category: Category, name: str) -> Category:
        """Обновляет название категории."""
        category.name = name.strip()
        category.save(update_fields=["name"])
        return category

    @staticmethod
    def delete_category(category: Category) -> None:
        """Удаляет пустую категорию, иначе выбрасывает CategoryHasRecipesError."""
        if category.recipes.exists():
            raise CategoryHasRecipesError("Нельзя удалить категорию, пока в ней есть рецепты.")
        try:
            category.delete()
        except ProtectedError as exc:
            raise CategoryHasRecipesError("Нельзя удалить категорию с рецептами.") from exc

    @staticmethod
    def list_ingredients() -> list[Ingredient]:
        """Возвращает список всех ингредиентов."""
        return list(Ingredient.objects.all().order_by("title"))

    @staticmethod
    def create_ingredient(title: str, unit: str) -> Ingredient:
        """Создаёт новый ингредиент."""
        return Ingredient.objects.create(title=title.strip(), unit=unit)

    @staticmethod
    def update_ingredient(ingredient: Ingredient, title: str, unit: str) -> Ingredient:
        """Обновляет название и единицу измерения ингредиента."""
        ingredient.title = title.strip()
        ingredient.unit = unit
        ingredient.save(update_fields=["title", "unit"])
        return ingredient

    @staticmethod
    def delete_ingredient(ingredient: Ingredient) -> None:
        """Удаляет ингредиент (связи RecipeIngredient удаляются каскадно)."""
        ingredient.delete()
