import * as state from "../core/state.js";
import { apiFetch } from "../core/api.js";
import * as dom from "../core/dom-cache.js";
import { appendMessage } from "../messages/message-renderer.js?v=6";
import { createRoomItem } from "./room-item.js";
import { getRoomDisplayName, getRoomMemberPreview } from "./room-formatters.js";
import { openMembersModal } from "../ui/members-modal.js?v=5";
import { updateChatAreaState } from "../chat/chat-input.js";
import { makeRoomItemActions } from "./room-menu-actions.js";

export async function loadRooms() {
  const response = await apiFetch("/rooms");
  const rooms = await response.json();
  const updated = rooms.find((r) => r.id === state.currentRoom?.id);
  if (updated) state.setCurrentRoom(updated);
  dom.roomList.replaceChildren(
    ...rooms.map((room) =>
      createRoomItem(
        room,
        makeRoomItemActions(room, {
          selectRoom,
          loadRooms,
          updateChatAreaState,
        }),
      ),
    ),
  );

  updateChatAreaState();

  if (rooms.length > 0 && !state.currentRoom) {
    await selectRoom(rooms[0], true);
  }
}

export async function selectRoom(room, skipReloadRooms = false) {
  state.setCurrentRoom(room);
  dom.currentRoomName.innerText = getRoomDisplayName(room);
  dom.roomStatus.innerText = room.is_private ? "" : getRoomMemberPreview(room);
  if (room.is_private || !room.is_owner) {
    dom.addMemberBtn.classList.add("hidden");
  } else {
    dom.addMemberBtn.classList.remove("hidden");
  }

  dom.currentRoomName.classList.remove("room-name-clickable");
  dom.currentRoomName.onclick = null;
  dom.roomStatus.classList.toggle("room-name-clickable", !room.is_private);
  dom.roomStatus.onclick = room.is_private
    ? null
    : () => openMembersModal(room, loadRooms, selectRoom);

  if (!skipReloadRooms) {
    await loadRooms();
  }

  const response = await apiFetch(`/rooms/${room.id}/messages`);
  const messages = await response.json();
  dom.messagesContainer.innerHTML = "";
  messages.forEach(appendMessage);
  dom.scrollToBottom();

  apiFetch(`/rooms/${room.id}/read`, { method: "POST" }).catch(() => {});

  updateChatAreaState();
}
