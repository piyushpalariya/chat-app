import * as state from "../core/state.js";
import { messagesContainer } from "../core/dom-cache.js";
import { attachSentExtras } from "./sent-message-actions.js?v=6";

const esc = (s) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

export function appendMessage(message) {
  const username = message.username || message.sender?.username || "Unknown";
  const isMe =
    username === state.currentUser.username ||
    message.user_id === state.currentUser.id;

  const div = document.createElement("div");
  div.className = `message ${isMe ? "sent" : "received"}`;
  div.dataset.messageId = message.id;
  div.dataset.senderId = message.user_id;
  div.innerHTML = `
    <div class="message-info">${esc(isMe ? "You" : username)} &bull; ${new Date(message.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}${message.is_edited ? " &bull; Edited" : ""}</div>
    <div class="message-content">${esc(message.content)}</div>
  `;

  if (isMe) attachSentExtras(div, message);
  messagesContainer.appendChild(div);
}
