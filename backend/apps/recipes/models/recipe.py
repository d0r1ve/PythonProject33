"""Модели Recipe, RecipeImage, RecipeIngredient и Step в 3 НФ."""

from decimal import Decimal
from django.db import models
from apps.accounts.models import User
from apps.recipes.models.taxonomy import Category, Ingredient, UNIT_CHOICES


class Recipe(models.Model):
    """Рецепт блюда с поддержкой мягкого удаления deleted_at."""

    DIFFICULTY_EASY = "легко"
    DIFFICULTY_MEDIUM = "средне"
    DIFFICULTY_HARD = "сложно"
    DIFFICULTY_CHOICES = [
        (DIFFICULTY_EASY, "легко"),
        (DIFFICULTY_MEDIUM, "средне"),
        (DIFFICULTY_HARD, "сложно"),
    ]

    title = models.CharField(max_length=20)
    description = models.CharField(max_length=250)
    cooking_time = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=16, choices=DIFFICULTY_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="recipes")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recipes")
    image_path = models.CharField(max_length=500, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "recipes"
        ordering = ["-created_at", "-id"]

    @property
    def is_deleted(self) -> bool:
        """Показывает, помечен ли рецепт на мягкое удаление."""
        return self.deleted_at is not None


class RecipeImage(models.Model):
    """Изображение рецепта: оригинал, файл с водяным знаком и миниатюра WebP."""

    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="images")
    original_path = models.CharField(max_length=500)
    path = models.CharField(max_length=500)
    thumbnail = models.CharField(max_length=500)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = "recipe_images"
        ordering = ["-is_default", "id"]


class RecipeIngredient(models.Model):
    """Связь рецепта с ингредиентом, количеством и единицей измерения."""

    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="recipe_ingredients")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name="recipe_links")
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)

    class Meta:
        db_table = "recipe_ingredients"
        constraints = [
            models.UniqueConstraint(fields=["recipe", "ingredient"], name="uq_recipe_ingredient"),
        ]


class Step(models.Model):
    """Шаг приготовления рецепта в заданном порядке."""

    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="steps")
    title = models.CharField(max_length=40)
    description = models.CharField(max_length=255)
    order = models.PositiveIntegerField()

    class Meta:
        db_table = "steps"
        ordering = ["order", "id"]
