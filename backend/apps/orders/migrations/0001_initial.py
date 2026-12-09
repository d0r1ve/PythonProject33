"""Начальная миграция таблиц покупок и прогресса по шагам."""

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    """Создаёт таблицы purchases и purchase_step_progress в 3 НФ."""

    initial = True
    dependencies = [("accounts", "0001_initial"), ("recipes", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="Purchase",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("amount", models.DecimalField(decimal_places=2, max_digits=10)),
                ("status", models.CharField(choices=[("pending", "pending"), ("paid", "paid"), ("failed", "failed"), ("expired", "expired")], default="pending", max_length=16)),
                ("paid_at", models.DateTimeField(blank=True, null=True)),
                ("expires_at", models.DateTimeField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("recipe", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="purchases", to="recipes.recipe")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="purchases", to="accounts.user")),
            ],
            options={"db_table": "purchases", "ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="PurchaseStepProgress",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("completed", models.BooleanField(default=False)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("purchase", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="step_progress", to="orders.purchase")),
                ("step", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="purchase_progress", to="recipes.step")),
            ],
            options={"db_table": "purchase_step_progress"},
        ),
        migrations.AddConstraint(model_name="purchasestepprogress", constraint=models.UniqueConstraint(fields=("purchase", "step"), name="uq_purchase_step")),
    ]
