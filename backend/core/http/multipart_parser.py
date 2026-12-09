"""Парсер данных запроса из JSON, multipart/form-data (включая PUT/PATCH) и bracket-полей."""

from io import BytesIO
import json
import re
from typing import Any
from django.http import HttpRequest, QueryDict
from django.http.multipartparser import MultiPartParser, MultiPartParserError
from django.utils.datastructures import MultiValueDict

BRACKET_RE = re.compile(r"^([a-zA-Z0-9_]+)\[(\d+)\]\[([a-zA-Z0-9_]+)\]$")


def parse_json_body(request: HttpRequest) -> dict[str, Any]:
    """Безопасно извлекает JSON-объект из тела HTTP-запроса."""
    try:
        raw = request.body.decode("utf-8") if request.body else "{}"
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {}


def parse_multipart_request(request: HttpRequest) -> tuple[QueryDict, MultiValueDict]:
    """Разбирает multipart/form-data для POST, PUT и PATCH через MultiPartParser Django."""
    if request.method == "POST":
        return request.POST, request.FILES
    raw_body = request.body
    meta = request.META.copy()
    content_type = meta.get("CONTENT_TYPE") or meta.get("HTTP_CONTENT_TYPE", "")
    if content_type:
        meta["CONTENT_TYPE"] = content_type
    meta.setdefault("CONTENT_LENGTH", str(len(raw_body)))
    try:
        parser = MultiPartParser(
            meta,
            BytesIO(raw_body),
            list(request.upload_handlers),
            request.encoding,
        )
        return parser.parse()
    except MultiPartParserError:
        return QueryDict(encoding=request.encoding), MultiValueDict()


def parse_nested_list(data: Any, field_name: str) -> list[dict[str, Any]]:
    """Извлекает массив объектов из JSON-строки или ключей field[i][key]."""
    raw_val = data.get(field_name)
    if isinstance(raw_val, str) and raw_val.strip():
        try:
            decoded = json.loads(raw_val)
            return decoded if isinstance(decoded, list) else []
        except json.JSONDecodeError:
            return []
    grouped: dict[int, dict[str, Any]] = {}
    for key in data:
        match = BRACKET_RE.match(key)
        if match and match.group(1) == field_name:
            idx, sub_key = int(match.group(2)), match.group(3)
            grouped.setdefault(idx, {})[sub_key] = data.get(key)
    return [grouped[idx] for idx in sorted(grouped.keys())]


def parse_id_list(data: Any, field_name: str) -> list[int]:
    """Извлекает список целых ID из списка, JSON-строки или key[]."""
    raw = data.get(field_name)
    if isinstance(raw, list):
        return [int(x) for x in raw if str(x).strip().isdigit()]
    if isinstance(raw, str) and raw.strip():
        try:
            decoded = json.loads(raw)
            if isinstance(decoded, list):
                return [int(x) for x in decoded if str(x).strip().isdigit()]
        except json.JSONDecodeError:
            pass
    values = data.getlist(f"{field_name}[]") if hasattr(data, "getlist") else []
    if not values and hasattr(data, "getlist"):
        values = data.getlist(field_name)
    return [int(x) for x in values if str(x).strip().isdigit()]
