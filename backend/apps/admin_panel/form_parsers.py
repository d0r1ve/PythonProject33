"""Разбор полей формы создания/редактирования рецепта в админ-панели."""

from typing import Any
from django.http import HttpRequest


def extract_admin_recipe_data(request: HttpRequest) -> dict[str, Any]:
    """Собирает поля рецепта, массивы ингредиентов, шагов и выбора изображений."""
    post = request.POST
    ing_ids = post.getlist("ingredient_id")
    ing_qtys = post.getlist("ingredient_quantity")
    ing_units = post.getlist("ingredient_unit")
    ingredients: list[dict[str, Any]] = []
    for idx, ing_id in enumerate(ing_ids):
        qty = ing_qtys[idx] if idx < len(ing_qtys) else ""
        unit = ing_units[idx] if idx < len(ing_units) else ""
        if str(ing_id).strip() or str(qty).strip():
            ingredients.append({"id": ing_id, "quantity": qty, "unit": unit})
    step_titles = post.getlist("step_title")
    step_descs = post.getlist("step_description")
    steps: list[dict[str, Any]] = []
    for idx in range(max(len(step_titles), len(step_descs))):
        title = step_titles[idx] if idx < len(step_titles) else ""
        desc = step_descs[idx] if idx < len(step_descs) else ""
        if str(title).strip() or str(desc).strip():
            steps.append({"title": title, "description": desc})
    delete_ids = [int(x) for x in post.getlist("delete_image_ids") if x.isdigit()]
    return {
        "fields": {
            "title": post.get("title", ""),
            "description": post.get("description", ""),
            "cooking_time": post.get("cooking_time", ""),
            "difficulty": post.get("difficulty", ""),
            "price": post.get("price", ""),
            "category_id": post.get("category_id", ""),
        },
        "ingredients": ingredients,
        "steps": steps,
        "delete_image_ids": delete_ids,
        "default_choice": post.get("default_image_choice", "new:0"),
        "files": request.FILES.getlist("images"),
    }
