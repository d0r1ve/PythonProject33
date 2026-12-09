"""Эндпоинты REST API для отметки выполнения шагов и просмотра прогресса."""

from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from apps.api.decorators import require_user_bearer
from apps.orders.models import Purchase
from apps.orders.services.progress_service import (
    PurchaseRequiredError, StepProgressService,
)
from apps.orders.services.purchase_service import PurchaseService
from apps.recipes.models.recipe import Step
from core.http.json_responses import (
    forbidden_json, message_json, ok_json, validation_error_json,
)
from core.http.multipart_parser import parse_json_body


@csrf_exempt
@require_POST
@require_user_bearer
def complete_step_view(request: HttpRequest, step_id: int) -> HttpResponse:
    """POST /api/steps/{stepId}/complete: отмечает шаг выполненным для купленного рецепта."""
    data = parse_json_body(request)
    raw_recipe_id = str(data.get("recipe_id") or "")
    completed = data.get("completed")
    if not raw_recipe_id.isdigit() or not isinstance(completed, bool):
        return validation_error_json({"recipe_id": ["Укажите recipe_id и boolean completed."]})
    step = Step.objects.filter(id=step_id, recipe_id=int(raw_recipe_id)).first()
    if not step:
        return message_json("Step not found", 404)
    user = request.api_user  # type: ignore[attr-defined]
    try:
        progress = StepProgressService.set_step_completed(user, int(raw_recipe_id), step, completed)
    except PurchaseRequiredError:
        return forbidden_json()
    return ok_json({
        "id": step.id,
        "recipe_id": step.recipe_id,
        "title": step.title,
        "description": step.description,
        "order": step.order,
        "completed": progress.completed,
    })


@require_GET
@require_user_bearer
def purchase_progress_view(request: HttpRequest, purchase_id: int) -> HttpResponse:
    """GET /api/purchase/{id}/progress: сводка total_steps, completed_steps и шаги."""
    PurchaseService.expire_stale_purchases()
    purchase = Purchase.objects.select_related("recipe").filter(id=purchase_id).first()
    if not purchase:
        return message_json("Purchase not found", 404)
    user = request.api_user  # type: ignore[attr-defined]
    if purchase.user_id != user.id:
        return forbidden_json()
    return ok_json(StepProgressService.build_progress(purchase))
