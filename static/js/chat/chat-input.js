import * as state from "../core/state.js";
import {
  chatForm,
  messageInput,
  currentRoomName,
  roomStatus,
} from "../core/dom-cache.js";
import { sendTypingEvent } from "../socket/connection.js";

const socketReady = () => state.socket?.readyState === WebSocket.OPEN;

export function updateChatAreaState() {
  const container = document.querySelector(".chat-input-container");
  if (!container) return;

  const room = state.currentRoom;
  if (!room) {
    container.style.display = "none";
    currentRoomName.innerText = "";
    roomStatus.innerText = "";
    return;
  }

  container.style.display = "block";
  const blocked = room.is_private && (room.is_blocked || room.am_blocked);
  let banner = container.querySelector(".blocked-banner");

  chatForm.style.display = blocked ? "none" : "flex";
  if (blocked) {
    if (!banner) {
      banner = document.createElement("div");
      banner.className = "blocked-banner";
      banner.style.cssText =
        "padding:10px;text-align:center;color:var(--text-muted);font-size:0.85rem;";
      container.appendChild(banner);
    }
    banner.textContent = room.am_blocked
      ? "You have been blocked by this user."
      : "You have blocked this user. Unblock from the sidebar to send messages.";
    banner.style.display = "block";
  } else if (banner) {
    banner.style.display = "none";
  }
}

chatForm.onsubmit = (e) => {
  e.preventDefault();
  const content = messageInput.value.trim();
  if (!state.currentRoom || !content || !socketReady()) return;
  state.socket.send(
    JSON.stringify({
      type: "message.send",
      payload: {
        client_message_id: crypto.randomUUID(),
        content,
        room_id: state.currentRoom.id,
      },
    }),
  );
  sendTypingEvent("typing.stop");
  messageInput.value = "";
};

messageInput.oninput = () => {
  if (!state.currentRoom || !socketReady()) return;
  sendTypingEvent("typing.start");
  clearTimeout(state.typingTimer);
  state.setTypingTimer(setTimeout(() => sendTypingEvent("typing.stop"), 1000));
};
