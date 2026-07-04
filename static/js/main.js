import * as state from "./core/state.js";
import { initApp } from "./auth/session.js?v=5";
import "./chat/chat-input.js";
import "./rooms/room-create-actions.js?v=5";
import "./ui/ui-events.js";

if (state.token) {
  initApp();
}
