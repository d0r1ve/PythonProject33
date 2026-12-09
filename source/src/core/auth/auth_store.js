import { computed, ref } from "vue";
import { apiRequest } from "../http/api_client";

const TOKEN_KEY = "token";
const tokenRef = ref(localStorage.getItem(TOKEN_KEY) || "");
const userRef = ref(null);

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || "";
}

export function setToken(newToken) {
  localStorage.setItem(TOKEN_KEY, newToken);
  tokenRef.value = newToken;
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
  tokenRef.value = "";
  userRef.value = null;
}

/**
 * Реактивное состояние авторизации; в localStorage хранится строго только token.
 */
export function useAuthStore() {
  const hasToken = computed(() => Boolean(tokenRef.value));

  const loadMe = async () => {
    if (!getToken()) return null;
    try {
      const me = await apiRequest("/api/me");
      userRef.value = me;
      return me;
    } catch {
      return null;
    }
  };

  return { token: tokenRef, user: userRef, hasToken, loadMe, setToken, clearToken };
}
