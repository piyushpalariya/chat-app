import * as state from "../core/state.js";

export function getRoomDisplayName(room) {
  if (room.is_private && state.currentUser) {
    return (
      room.members.find((m) => m.id !== state.currentUser.id)?.username ??
      room.name
    );
  }
  return room.name;
}

export function getRoomMemberPreview(room) {
  if (room.is_private) return "";
  const names = room.members.map((m) => m.username);
  return names.length <= 2
    ? names.join(", ")
    : `${names.slice(0, 2).join(", ")} ...`;
}

export function getRoomSubtitle(room) {
  if (!room.last_message) return getRoomMemberPreview(room);
  const words = room.last_message.trim().split(/\s+/).slice(0, 3).join(" ");
  const sender =
    room.last_message_sender === state.currentUser?.username
      ? "You"
      : room.last_message_sender;
  return `${sender}: ${words}...`;
}
