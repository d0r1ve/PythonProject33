"""Модели справочников: Category (PROTECT) и Ingredient (CASCADE в связях)."""

from django.db import models

ALLOWED_UNITS = ("шт", "л", "кг", "мг", "ст.л.")
UNIT_CHOICES = [(unit, unit) for unit in ALLOWED_UNITS]


class Category(models.Model):
    """Категория кухни мира, защищённая от удаления при наличии рецептов."""

    name = models.CharField(max_length=40, unique=True)

    class Meta:
        db_table = "categories"
        ordering = ["name"]

    def __str__(self) -> str:
        """Возвращает название категории."""
        return self.name


class Ingredient(models.Model):
    """Справочный ингредиент с допустимой единицей измерения."""

    title = models.CharField(max_length=20, unique=True)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)

    class Meta:
        db_table = "ingredients"
        ordering = ["title"]

    def __str__(self) -> str:
        """Возвращает название и единицу измерения ингредиента."""
        return f"{self.title} ({self.unit})"
