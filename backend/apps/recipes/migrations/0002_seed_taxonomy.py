"""Миграция начальных справочников категорий и ингредиентов."""

from django.db import migrations

INITIAL_CATEGORIES = [
    "Итальянская",
    "Японская",
    "Русская",
    "Грузинская",
    "Французская",
]

INITIAL_INGREDIENTS = [
    ("Мука", "кг"),
    ("Сыр", "кг"),
    ("Томаты", "кг"),
    ("Молоко", "л"),
    ("Яйца", "шт"),
    ("Масло оливковое", "ст.л."),
]


def seed_taxonomy(apps, schema_editor) -> None:
    """Создаёт базовые категории и ингредиенты при пустых таблицах."""
    category_model = apps.get_model("recipes", "Category")
    ingredient_model = apps.get_model("recipes", "Ingredient")
    if not category_model.objects.exists():
        category_model.objects.bulk_create(
            [category_model(name=name) for name in INITIAL_CATEGORIES]
        )
    if not ingredient_model.objects.exists():
        ingredient_model.objects.bulk_create(
            [ingredient_model(title=title, unit=unit) for title, unit in INITIAL_INGREDIENTS]
        )


def unseed_taxonomy(apps, schema_editor) -> None:
    """Удаляет только неиспользуемые начальные справочные записи."""
    category_model = apps.get_model("recipes", "Category")
    ingredient_model = apps.get_model("recipes", "Ingredient")
    category_model.objects.filter(name__in=INITIAL_CATEGORIES, recipes__isnull=True).delete()
    ingredient_model.objects.filter(
        title__in=[t for t, _ in INITIAL_INGREDIENTS], recipe_links__isnull=True
    ).delete()


class Migration(migrations.Migration):
    """Регистрирует стартовые категории и ингредиенты."""

    dependencies = [("recipes", "0001_initial")]
    operations = [migrations.RunPython(seed_taxonomy, unseed_taxonomy)]
