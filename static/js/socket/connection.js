import * as state from "../core/state.js";
import { connectionStatus } from "../core/dom-cache.js";
import { handleSocketMessage } from "./message-handlers.js";

const setStatus = (text, color) => {
  connectionStatus.innerText = text;
  connectionStatus.style.color = color;
};

export function connectWebSocket() {
  if (!state.token) return;
  if (state.socket?.readyState === WebSocket.OPEN) return;

  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  state.setSocket(
    new WebSocket(`${protocol}//${window.location.host}/ws/${state.token}`),
  );

  state.socket.onopen = () => setStatus("Connected", "var(--success)");
  state.socket.onmessage = (e) => handleSocketMessage(JSON.parse(e.data));
  state.socket.onclose = () => {
    if (!state.token) return;
    setStatus("Reconnecting...", "var(--text-muted)");
    clearTimeout(state.reconnectTimer);
    state.setReconnectTimer(setTimeout(connectWebSocket, 3000));
  };
}

export function sendTypingEvent(type) {
  state.socket.send(
    JSON.stringify({ type, payload: { room_id: state.currentRoom.id } }),
  );
}
