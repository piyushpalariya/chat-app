import * as state from "../core/state.js";
import { renderSingleGreyTick, renderDoubleBlueTicks } from "./read-receipts.js";
import { startEditMessage } from "./message-edit.js?v=6";

const EDIT_WINDOW = 60 * 1000;

export function attachSentExtras(div, message) {
  const rawTs = message.timestamp;
  const ts = rawTs ? new Date(rawTs.endsWith("Z") || rawTs.includes("+") ? rawTs : rawTs + "Z").getTime() : 0;
  const age = Date.now() - ts;
  if (ts && age <= EDIT_WINDOW) {
    const actions = document.createElement("div");
    actions.className = "message-actions";

    const editBtn = document.createElement("button");
    editBtn.className = "msg-action-btn";
    editBtn.title = "Edit message";
    editBtn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>`;
    editBtn.onclick = () => startEditMessage(message.id, message.content);

    actions.appendChild(editBtn);
    div.appendChild(actions);

    const remaining = EDIT_WINDOW - age;
    if (remaining > 0) setTimeout(() => actions.remove(), remaining);
  }

  const tickStatus = document.createElement("div");
  tickStatus.className = "tick-status";
  const readByOthers = (message.read_by || []).some(
    (u) => u.id !== state.currentUser.id,
  );
  (readByOthers ? renderDoubleBlueTicks : renderSingleGreyTick)(tickStatus);
  div.appendChild(tickStatus);
}
