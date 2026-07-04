import * as state from "../core/state.js";
import { apiFetch } from "../core/api.js";
import * as dom from "../core/dom-cache.js";

export async function openMembersModal(room, reloadRooms, selectRoom) {
  if (!room || room.is_private) return;

  try {
    const res = await apiFetch(`/rooms/${room.id}/members`);
    const members = await res.json();

    dom.membersModalTitle.innerText = "Members";
    dom.membersList.innerHTML = members
      .map(
        (m) => `
      <li class="${m.id === state.currentUser.id ? "" : "member-chat-row"}" ${m.id === state.currentUser.id ? "" : `data-chat-username="${m.username}"`}>
        <span class="${m.id === state.currentUser.id ? "member-chat-link-disabled" : "member-chat-link"}">${m.username}</span>
        <span class="member-actions">
          ${
            room.is_owner && m.id !== state.currentUser.id
              ? `<button class="btn-remove-member" data-uid="${m.id}" data-username="${m.username}">Remove</button>`
              : ""
          }
        </span>
      </li>
    `,
      )
      .join("");

    dom.membersList.onclick = async (e) => {
      const btn = e.target.closest("button[data-uid]");
      if (btn) {
        if (!confirm(`Remove ${btn.dataset.username} from the group?`)) return;
        try {
          await apiFetch(`/rooms/${room.id}/members/${btn.dataset.uid}`, {
            method: "DELETE",
          });
          await openMembersModal(room, reloadRooms, selectRoom);
          await reloadRooms();
        } catch (err) {
          alert(err.message);
        }
        return;
      }

      const chatTarget = e.target.closest("[data-chat-username]");
      if (!chatTarget) return;
      try {
        const res = await apiFetch("/rooms/private", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ recipient_username: chatTarget.dataset.chatUsername }),
        });
        const privateRoom = await res.json();
        dom.membersModal.classList.add("hidden");
        await reloadRooms();
        await selectRoom(privateRoom);
      } catch (err) {
        alert(err.message);
      }
    };

    dom.membersModal.classList.remove("hidden");
  } catch (err) {
    alert(err.message);
  }
}
