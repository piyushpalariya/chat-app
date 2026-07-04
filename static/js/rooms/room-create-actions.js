import * as state from "../core/state.js";
import { apiFetch } from "../core/api.js";
import * as dom from "../core/dom-cache.js";
import { loadRooms, selectRoom } from "./room-service.js?v=5";

async function roomAction(promptText, url, makeBody, closeSocket = false) {
  const value = prompt(promptText)?.trim();
  if (!value) return;
  try {
    const res = await apiFetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(makeBody(value)),
    });
    const room = await res.json();
    await loadRooms();
    await selectRoom(room);
    if (closeSocket && state.socket) state.socket.close();
  } catch (err) {
    alert(err.message);
  }
}

dom.createRoomBtn.onclick = () =>
  roomAction("Enter group room name:", "/rooms", (name) => ({
    name,
    is_private: false,
  }));

dom.privateChatBtn.onclick = () =>
  roomAction(
    "Enter recipient username:",
    "/rooms/private",
    (u) => ({ recipient_username: u }),
    true,
  );

dom.addMemberBtn.onclick = () => {
  if (!state.currentRoom || state.currentRoom.is_private) return;
  roomAction(
    "Enter username to add:",
    `/rooms/${state.currentRoom.id}/members`,
    (u) => ({ username: u }),
    true,
  );
};
