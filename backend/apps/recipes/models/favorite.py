"""Модель избранных рецептов пользователя."""

from django.db import models
from apps.accounts.models import User
from apps.recipes.models.recipe import Recipe


class Favorite(models.Model):
    """Уникальная связь пользователя с избранным рецептом."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favorites")
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="favorited_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "favorites"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "recipe"], name="uq_user_favorite"),
        ]
