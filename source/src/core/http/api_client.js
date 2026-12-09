import router from "../../router";
import { clearToken, getToken } from "../auth/auth_store";

const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
const CLIENT_LOGIN = import.meta.env.VITE_CLIENT_LOGIN || "champ_client";
const PUBLIC_PATHS = new Set(["/api/register", "/api/auth", "/api/webhook"]);

/**
 * Выполняет HTTP-запрос к REST API с заголовком Client и Bearer-токеном.
 */
export async function apiRequest(path, options = {}) {
  const { method = "GET", body = null, isFormData = false, fullUrl = null } = options;
  const headers = { Client: CLIENT_LOGIN };
  const token = getToken();
  if (token && !PUBLIC_PATHS.has(path)) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (body && !isFormData) {
    headers["Content-Type"] = "application/json";
  }
  const targetUrl = fullUrl || `${API_BASE}${path}`;
  const response = await fetch(targetUrl, {
    method,
    headers,
    body: body ? (isFormData ? body : JSON.stringify(body)) : undefined,
  });
  const payload = await response.json().catch(() => ({}));
  if (response.status === 401) {
    clearToken();
    router.push({ name: "login" });
  }
  if (!response.ok) {
    const error = new Error(payload.message || "Ошибка запроса");
    error.status = response.status;
    error.errors = payload.errors || {};
    throw error;
  }
  return payload;
}

/**
 * Преобразует относительный путь медиафайла в рабочий URL.
 */
export function resolveMediaUrl(path) {
  if (!path) return "";
  if (path.startsWith("http://") || path.startsWith("https://")) return path;
  return `${API_BASE}${path}`;
}
