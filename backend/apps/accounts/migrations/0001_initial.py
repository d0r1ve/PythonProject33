"""Начальная миграция таблицы пользователей."""

from django.db import migrations, models


class Migration(migrations.Migration):
    """Создаёт таблицу users в 3 НФ."""

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="User",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=150)),
                ("email", models.EmailField(max_length=254, unique=True)),
                ("password", models.CharField(max_length=255)),
                ("role", models.CharField(choices=[("admin", "admin"), ("user", "user")], default="user", max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"db_table": "users", "ordering": ["-id"]},
        ),
    ]
