import * as state from "../core/state.js";
import { getRoomDisplayName, getRoomSubtitle } from "./room-formatters.js";
import { addMenuItem } from "../ui/menu.js";

const DOTS_SVG = `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="5" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="12" cy="19" r="1"/></svg>`;

export function createRoomItem(room, actions) {
  const isActive = state.currentRoom?.id === room.id;
  const div = document.createElement("div");
  div.className = `room-item ${isActive ? "active" : ""}`;
  div.onclick = () => actions.onSelect();
  div.innerHTML = `
    <div class="room-icon">${room.is_private ? "@" : "#"}</div>
    <div style="flex:1;min-width:0;">
      <div style="font-weight:600;">${getRoomDisplayName(room)}</div>
      <div style="font-size:0.7rem;color:var(--text-muted);">${getRoomSubtitle(room)}</div>
    </div>
    <div style="position:relative;">
      <button class="room-menu-btn">${DOTS_SVG}</button>
      <div class="room-menu-dropdown" style="display:none;"></div>
    </div>
  `;

  const menuBtn = div.querySelector(".room-menu-btn");
  const dropdown = div.querySelector(".room-menu-dropdown");

  menuBtn.onclick = (e) => {
    e.stopPropagation();
    document.querySelectorAll(".room-menu-dropdown").forEach((d) => {
      if (d !== dropdown) d.style.display = "none";
    });
    dropdown.style.display =
      dropdown.style.display === "none" ? "block" : "none";
  };

  addMenuItem(dropdown, "Clear Chat", false, () => actions.onClear(room));

  if (room.is_private) {
    addMenuItem(dropdown, "Delete Chat", true, () => actions.onDelete(room));
    const other =
      state.currentUser &&
      room.members.find((m) => m.id !== state.currentUser.id);
    if (other) {
      const blocked = room.is_blocked;
      addMenuItem(dropdown, blocked ? "Unblock" : "Block", !blocked, () =>
        blocked ? actions.onUnblock(room, other) : actions.onBlock(room, other),
      );
    }
  } else {
    addMenuItem(dropdown, "Exit Group", true, () => actions.onExit(room));
    if (room.is_owner) {
      addMenuItem(dropdown, "Delete Group", true, () =>
        actions.onDeleteGroup(room),
      );
    }
  }

  return div;
}
