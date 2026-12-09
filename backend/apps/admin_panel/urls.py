"""Маршруты серверной админ-панели /admin."""

from django.urls import path
from apps.admin_panel.views import (
    auth_views, category_views, ingredient_views,
    order_views, recipe_edit_views, recipe_list_views,
)

urlpatterns = [
    path("", auth_views.admin_index_view, name="admin_index"),
    path("login/", auth_views.admin_login_view, name="admin_login"),
    path("logout/", auth_views.admin_logout_view, name="admin_logout"),
    path("recipes/", recipe_list_views.admin_recipes_list_view, name="admin_recipes"),
    path("recipes/create/", recipe_edit_views.admin_recipe_create_view, name="admin_recipe_create"),
    path("recipes/<int:recipe_id>/edit/", recipe_edit_views.admin_recipe_edit_view, name="admin_recipe_edit"),
    path("recipes/<int:recipe_id>/soft-delete/", recipe_list_views.admin_recipe_soft_delete_view, name="admin_recipe_soft_delete"),
    path("recipes/<int:recipe_id>/restore/", recipe_list_views.admin_recipe_restore_view, name="admin_recipe_restore"),
    path("recipes/<int:recipe_id>/hard-delete/", recipe_list_views.admin_recipe_hard_delete_view, name="admin_recipe_hard_delete"),
    path("categories/", category_views.admin_categories_view, name="admin_categories"),
    path("categories/<int:category_id>/delete/", category_views.admin_category_delete_view, name="admin_category_delete"),
    path("ingredients/", ingredient_views.admin_ingredients_view, name="admin_ingredients"),
    path("ingredients/<int:ingredient_id>/delete/", ingredient_views.admin_ingredient_delete_view, name="admin_ingredient_delete"),
    path("orders/", order_views.admin_orders_view, name="admin_orders"),
    path("orders/<int:purchase_id>/delete/", order_views.admin_order_delete_view, name="admin_order_delete"),
]
