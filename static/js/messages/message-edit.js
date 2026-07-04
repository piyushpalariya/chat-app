import * as state from "../core/state.js";

export function startEditMessage(messageId, currentContent) {
  const trimmed = prompt("Edit message:", currentContent)?.trim();
  if (trimmed && trimmed !== currentContent) {
    state.socket.send(
      JSON.stringify({
        type: "message.edit",
        payload: { message_id: messageId, content: trimmed },
      }),
    );
  }
}
