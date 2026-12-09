"""Просмотр и удаление заказов (только failed или expired) в админ-панели."""

from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.admin_panel.decorators import require_admin_session
from apps.orders.models import Purchase
from apps.orders.services.purchase_service import PurchaseService

STATUS_LABELS = {
    Purchase.STATUS_PENDING: "Ожидает оплаты",
    Purchase.STATUS_PAID: "Оплачен",
    Purchase.STATUS_FAILED: "Ошибка оплаты",
    Purchase.STATUS_EXPIRED: "Истекло время",
}


@require_admin_session
def admin_orders_view(request: HttpRequest) -> HttpResponse:
    """Список всех заказов с пагинацией по 5 на страницу."""
    PurchaseService.expire_stale_purchases()
    qs = Purchase.objects.select_related("user", "recipe").order_by("-created_at", "-id")
    paginator = Paginator(qs, 5)
    page_obj = paginator.get_page(request.GET.get("page") or 1)
    orders = [
        {
            "purchase": p,
            "status_label": STATUS_LABELS.get(p.status, p.status),
            "can_delete": p.status in {Purchase.STATUS_FAILED, Purchase.STATUS_EXPIRED},
        }
        for p in page_obj.object_list
    ]
    return render(
        request,
        "admin_panel/orders/list.html",
        {
            "page_title": "Заказы",
            "active_nav": "orders",
            "orders": orders,
            "page_obj": page_obj,
            "query_string": "",
        },
    )


@require_POST
@require_admin_session
def admin_order_delete_view(request: HttpRequest, purchase_id: int) -> HttpResponse:
    """Удаляет заказ на сервере только при статусе failed или expired."""
    PurchaseService.expire_stale_purchases()
    purchase = get_object_or_404(Purchase, id=purchase_id)
    if purchase.status not in {Purchase.STATUS_FAILED, Purchase.STATUS_EXPIRED}:
        return HttpResponse("Удаление доступно только для статусов failed и expired.", status=403)
    purchase.delete()
    return redirect("admin_orders")
