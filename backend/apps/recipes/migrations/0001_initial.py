"""Начальная миграция таблиц категорий, ингредиентов, рецептов, шагов и избранного."""

from decimal import Decimal
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    """Создаёт таблицы схемы рецептов в 3 НФ."""

    initial = True
    dependencies = [("accounts", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=40, unique=True)),
            ],
            options={"db_table": "categories", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Ingredient",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=20, unique=True)),
                ("unit", models.CharField(choices=[("шт", "шт"), ("л", "л"), ("кг", "кг"), ("мг", "мг"), ("ст.л.", "ст.л.")], max_length=10)),
            ],
            options={"db_table": "ingredients", "ordering": ["title"]},
        ),
        migrations.CreateModel(
            name="Recipe",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=20)),
                ("description", models.CharField(max_length=250)),
                ("cooking_time", models.PositiveIntegerField()),
                ("difficulty", models.CharField(choices=[("легко", "легко"), ("средне", "средне"), ("сложно", "сложно")], max_length=16)),
                ("price", models.DecimalField(decimal_places=2, default=Decimal("0.00"), max_digits=10)),
                ("image_path", models.CharField(blank=True, max_length=500, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="recipes", to="recipes.category")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="recipes", to="accounts.user")),
            ],
            options={"db_table": "recipes", "ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="RecipeImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("original_path", models.CharField(max_length=500)),
                ("path", models.CharField(max_length=500)),
                ("thumbnail", models.CharField(max_length=500)),
                ("is_default", models.BooleanField(default=False)),
                ("recipe", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="images", to="recipes.recipe")),
            ],
            options={"db_table": "recipe_images", "ordering": ["-is_default", "id"]},
        ),
        migrations.CreateModel(
            name="RecipeIngredient",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.DecimalField(decimal_places=2, max_digits=10)),
                ("unit", models.CharField(choices=[("шт", "шт"), ("л", "л"), ("кг", "кг"), ("мг", "мг"), ("ст.л.", "ст.л.")], max_length=10)),
                ("ingredient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="recipe_links", to="recipes.ingredient")),
                ("recipe", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="recipe_ingredients", to="recipes.recipe")),
            ],
            options={"db_table": "recipe_ingredients"},
        ),
        migrations.CreateModel(
            name="Step",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=40)),
                ("description", models.CharField(max_length=255)),
                ("order", models.PositiveIntegerField()),
                ("recipe", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="steps", to="recipes.recipe")),
            ],
            options={"db_table": "steps", "ordering": ["order", "id"]},
        ),
        migrations.CreateModel(
            name="Favorite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("recipe", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorited_by", to="recipes.recipe")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorites", to="accounts.user")),
            ],
            options={"db_table": "favorites", "ordering": ["-created_at"]},
        ),
        migrations.AddConstraint(model_name="recipeingredient", constraint=models.UniqueConstraint(fields=("recipe", "ingredient"), name="uq_recipe_ingredient")),
        migrations.AddConstraint(model_name="favorite", constraint=models.UniqueConstraint(fields=("user", "recipe"), name="uq_user_favorite")),
    ]
