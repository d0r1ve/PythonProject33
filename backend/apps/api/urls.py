"""Маршруты REST API (поддерживают запросы с завершающим слэшем и без него)."""

from django.urls import re_path
from apps.api.views import (
    auth_views, favorite_views, purchase_views, recipe_views,
    root_view, step_views, taxonomy_views, webhook_view,
)

urlpatterns = [
    re_path(r"^$", root_view.api_root_view, name="api_root"),
    re_path(r"^register/?$", auth_views.register_view),
    re_path(r"^auth/?$", auth_views.auth_view),
    re_path(r"^me/?$", auth_views.me_view),
    re_path(r"^categories/?$", taxonomy_views.categories_list_view),
    re_path(r"^ingredients/?$", taxonomy_views.ingredients_list_view),
    re_path(r"^recipes/?$", recipe_views.recipes_collection_view),
    re_path(r"^recipes/(?P<recipe_id>\d+)/?$", recipe_views.recipe_item_view),
    re_path(r"^favorites/?$", favorite_views.favorites_collection_view),
    re_path(r"^favorites/(?P<recipe_id>\d+)/?$", favorite_views.favorite_item_view),
    re_path(r"^purchase/?$", purchase_views.purchase_create_view),
    re_path(r"^purchases/?$", purchase_views.purchases_list_view),
    re_path(r"^purchase/(?P<purchase_id>\d+)/?$", purchase_views.purchase_detail_view),
    re_path(r"^purchase/(?P<purchase_id>\d+)/progress/?$", step_views.purchase_progress_view),
    re_path(r"^steps/(?P<step_id>\d+)/complete/?$", step_views.complete_step_view),
    re_path(r"^webhook/?$", webhook_view.payment_webhook_view),
    re_path(r"^.*$", root_view.api_not_found_view, name="api_catchall"),
]
