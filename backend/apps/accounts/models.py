"""Модель пользователя в 3 НФ для платформы «Кухни мира»."""

from django.db import models


class User(models.Model):
    """Пользователь системы с ролью admin или user."""

    ROLE_ADMIN = "admin"
    ROLE_USER = "user"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "admin"),
        (ROLE_USER, "user"),
    ]

    name = models.CharField(max_length=150)
    email = models.EmailField(max_length=254, unique=True)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, default=ROLE_USER)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "users"
        ordering = ["-id"]

    def __str__(self) -> str:
        """Возвращает email и роль пользователя."""
        return f"{self.email} ({self.role})"
