/**
 * Подключается к WebSocket-каналу уведомлений о новых рецептах с очисткой таймера.
 */
export function connectRecipeSocket(onRecipeCreated) {
  const configured = (import.meta.env.VITE_WS_URL || "").trim();
  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  const url = configured || `${proto}//${window.location.host}/ws/recipes/`;
  let socket = null;
  let reconnectTimer = null;
  let closedManually = false;

  const clearReconnect = () => {
    if (reconnectTimer !== null) {
      clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
  };

  const openSocket = () => {
    if (closedManually) return;
    socket = new WebSocket(url);
    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data?.type === "recipe_created" && data.id && data.title) {
          onRecipeCreated({ id: data.id, title: data.title });
        }
      } catch {
        // Игнорируем некорректные кадры
      }
    };
    socket.onclose = () => {
      if (!closedManually && reconnectTimer === null) {
        reconnectTimer = setTimeout(() => {
          reconnectTimer = null;
          openSocket();
        }, 3000);
      }
    };
  };

  openSocket();

  return () => {
    closedManually = true;
    clearReconnect();
    if (socket) {
      socket.onclose = null;
      socket.onmessage = null;
      socket.onerror = null;
      if (socket.readyState <= WebSocket.OPEN) socket.close();
      socket = null;
    }
  };
}
