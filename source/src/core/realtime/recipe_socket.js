/**
 * Подключается к WebSocket-каналу уведомлений о новых рецептах с безопасным закрытием.
 */
export function connectRecipeSocket(onRecipeCreated) {
  const configured = (import.meta.env.VITE_WS_URL || "").trim();
  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  const url = configured || `${proto}//${window.location.host}/ws/recipes/`;
  let socket = null;
  let closedManually = false;

  const openSocket = () => {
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
      if (!closedManually) {
        setTimeout(openSocket, 3000);
      }
    };
  };

  openSocket();

  return () => {
    closedManually = true;
    if (socket && socket.readyState <= WebSocket.OPEN) {
      socket.close();
    }
  };
}
