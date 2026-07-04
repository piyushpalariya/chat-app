import * as state from "../core/state.js";
import {
  typingStatus,
  messagesContainer,
  scrollToBottom,
} from "../core/dom-cache.js";
import { appendMessage } from "../messages/message-renderer.js?v=6";
import { renderDoubleBlueTicks } from "../messages/read-receipts.js";
import { loadRooms } from "../rooms/room-service.js?v=6";

const getMsg = (id) =>
  messagesContainer.querySelector(`[data-message-id="${id}"]`);

export function handleSocketMessage(message) {
  if (message.type === "error") return alert(message.detail);
  if (message.type === "pong" || message.type === "message.ack") return;

  const inRoom = state.currentRoom && message.room_id === state.currentRoom.id;
  const otherUser = message.user_id !== state.currentUser.id;

  if (
    (message.type === "typing.start" || message.type === "typing.stop") &&
    inRoom &&
    otherUser
  ) {
    typingStatus.innerText =
      message.type === "typing.stop"
        ? ""
        : state.currentRoom.is_private
          ? "typing..."
          : `${message.username} is typing...`;
    return;
  }

  if (message.type === "message.created") {
    if (inRoom) {
      appendMessage(message);
      scrollToBottom();
    }
    loadRooms().catch(() => {});
    return;
  }

  if (!inRoom) return;

  if (message.type === "message.updated") {
    const div = getMsg(message.id);
    if (!div) return;
    const content = div.querySelector(".message-content");
    if (content) content.textContent = message.content;
    const info = div.querySelector(".message-info");
    if (info && !info.textContent.includes("Edited"))
      info.textContent += " • Edited";
    return;
  }

  if (message.type === "room.read") {
    for (const id of message.read_message_ids || []) {
      const div = getMsg(id);
      if (!div) continue;
      if (
        parseInt(div.dataset.senderId, 10) !== state.currentUser.id ||
        !otherUser
      )
        continue;
      const tick = div.querySelector(".tick-status");
      if (tick) renderDoubleBlueTicks(tick);
    }
  }
}
