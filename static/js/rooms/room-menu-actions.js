import * as state from "../core/state.js";
import { apiFetch } from "../core/api.js";
import * as dom from "../core/dom-cache.js";

function clearCurrentRoomUI() {
  state.setCurrentRoom(null);
  dom.messagesContainer.innerHTML = "";
  dom.currentRoomName.innerText = "Select a room";
  dom.roomStatus.innerText = "";
  dom.addMemberBtn.classList.add("hidden");
}

function runConfirmed(message, action) {
  if (!confirm(message)) return;
  action().catch((err) => alert(err.message));
}

export function makeRoomItemActions(
  room,
  { selectRoom, loadRooms, updateChatAreaState },
) {
  const doDelete = (msg, url) => () =>
    runConfirmed(msg, async () => {
      await apiFetch(url, { method: "DELETE" });
      if (state.currentRoom?.id === room.id) clearCurrentRoomUI();
      await loadRooms();
    });

  return {
    onSelect: () => selectRoom(room).catch(() => {}),
    onClear: () =>
      runConfirmed("Clear all messages in this chat?", async () => {
        await apiFetch(`/rooms/${room.id}/clear`, { method: "POST" });
        if (state.currentRoom?.id === room.id)
          dom.messagesContainer.innerHTML = "";
      }),
    onDelete: doDelete("Delete this chat?", `/rooms/${room.id}`),
    onBlock: (_room, other) =>
      runConfirmed(`Block ${other.username}?`, async () => {
        await apiFetch("/blocks", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ blocked_username: other.username }),
        });
        await loadRooms();
      }),
    onUnblock: (_room, other) =>
      runConfirmed(`Unblock ${other.username}?`, async () => {
        await apiFetch(`/blocks/${other.id}`, { method: "DELETE" });
        await loadRooms();
        updateChatAreaState();
      }),
    onExit: doDelete("Exit this group?", `/rooms/${room.id}/leave`),
    onDeleteGroup: doDelete("Delete this group?", `/rooms/${room.id}/group`),
  };
}
