"""Корневые маршруты Django: админ-панель, REST API и медиафайлы."""

from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404, HttpRequest, HttpResponse
from django.urls import include, path, re_path
from django.views.static import serve


def serve_spa_fallback(request: HttpRequest) -> HttpResponse:
    """Отдаёт собранный SPA из source/dist при отсутствии внешнего Nginx."""
    dist_dir = Path(settings.BASE_DIR).parent / "source" / "dist"
    index_file = dist_dir / "index.html"
    if not index_file.exists():
        raise Http404("SPA bundle not built")
    rel = request.path.lstrip("/")
    candidate = (dist_dir / rel).resolve()
    if rel and candidate.is_file() and str(candidate).startswith(str(dist_dir.resolve())):
        return FileResponse(open(candidate, "rb"))
    return FileResponse(open(index_file, "rb"), content_type="text/html; charset=utf-8")


urlpatterns = [
    path("admin/", include("apps.admin_panel.urls")),
    path("api/", include("apps.api.urls")),
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    re_path(r"^(?!admin/|api/|media/|static/|ws/).*$", serve_spa_fallback),
]
