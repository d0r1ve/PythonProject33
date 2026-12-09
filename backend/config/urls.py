"""Корневые маршруты Django: админ-панель, REST API, медиафайлы и SPA."""

import mimetypes
from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404, HttpRequest, HttpResponse
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve

SPA_MIME_TYPES = {
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".webp": "image/webp",
    ".html": "text/html; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
}


def _guess_mime_type(target: Path) -> str:
    """Определяет MIME-тип статического файла с гарантией для JS/CSS/SVG/WebP."""
    suffix = target.suffix.lower()
    if suffix in SPA_MIME_TYPES:
        return SPA_MIME_TYPES[suffix]
    guessed, _ = mimetypes.guess_type(str(target))
    return guessed or "application/octet-stream"


def serve_spa_fallback(request: HttpRequest) -> HttpResponse:
    """Отдаёт статические ассеты или index.html собранного SPA из source/dist."""
    dist_dir = (Path(settings.BASE_DIR).parent / "source" / "dist").resolve()
    index_file = dist_dir / "index.html"
    if not index_file.exists():
        raise Http404("SPA bundle not built")
    rel = request.path.lstrip("/")
    candidate = (dist_dir / rel).resolve()
    if rel and candidate.is_file() and candidate.is_relative_to(dist_dir):
        return FileResponse(open(candidate, "rb"), content_type=_guess_mime_type(candidate))
    return FileResponse(open(index_file, "rb"), content_type="text/html; charset=utf-8")


urlpatterns = [
    path("admin", RedirectView.as_view(url="/admin/", permanent=False)),
    path("admin/", include("apps.admin_panel.urls")),
    path("api/", include("apps.api.urls")),
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    re_path(r"^(?!(?:admin|api|media|static|ws)(?:/|$)).*$", serve_spa_fallback),
]
