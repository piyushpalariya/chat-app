import logging

from fastapi import HTTPException, WebSocket
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db import models
from app import schemas
from app.realtime.broadcasting import broadcast_room_event
from app.services.message_service import edit_message, broadcast_message_updated, mark_messages_read, broadcast_room_read, create_room_message

logger = logging.getLogger(__name__)
ACCESS_DENIED = {"type": "error", "detail": "Room access denied"}


def _get_room_or_error(db: Session, room_id: int, user: models.User) -> models.Room | None:
    room = db.query(models.Room).filter_by(id=room_id).first()
    if room is None or not any(member.id == user.id for member in room.members):
        return None
    return room


def _is_blocked(db: Session, user_id: int, other_id: int) -> bool:
    filters = or_(
        (models.Block.blocker_id == user_id) & (models.Block.blocked_id == other_id),
        (models.Block.blocker_id == other_id) & (models.Block.blocked_id == user_id),
    )
    return db.query(models.Block).filter(filters).first() is not None


async def handle_ping(websocket_conn: WebSocket) -> None:
    await websocket_conn.send_json({"type": "pong"})


async def handle_typing(event_data: schemas.WebSocketEvent, user: models.User, db: Session) -> dict | None:
    room = _get_room_or_error(db, int(event_data.payload.get("room_id")), user)
    if room is None:
        return ACCESS_DENIED
    await broadcast_room_event(room, {
        "type": event_data.type,
        "room_id": room.id,
        "user_id": user.id,
        "username": user.username,
    })
    return None


async def handle_message_edit(event_data: schemas.WebSocketEvent, user: models.User, db: Session) -> dict | None:
    message_id = int(event_data.payload.get("message_id"))
    new_content = event_data.payload.get("content", "").strip()
    if not new_content:
        return {"type": "error", "detail": "Content cannot be empty"}
    try:
        message = edit_message(db, message_id, user.id, new_content)
    except HTTPException as exc:
        return {"type": "error", "detail": exc.detail}
    broadcast_message_updated(message)
    return None


async def handle_room_read(event_data: schemas.WebSocketEvent, user: models.User, db: Session) -> dict | None:
    room = _get_room_or_error(db, int(event_data.payload.get("room_id")), user)
    if room is None:
        return ACCESS_DENIED
    read_ids = mark_messages_read(db, room, user)
    broadcast_room_read(room, user, read_ids)
    return None


async def handle_message_send(
    websocket_conn: WebSocket,
    message_data: schemas.MessageBase,
    client_message_id: str | None,
    user: models.User,
    db: Session,
) -> dict | None:
    room = _get_room_or_error(db, message_data.room_id, user)
    if room is None:
        return ACCESS_DENIED

    if room.is_private:
        other = next((m for m in room.members if m.id != user.id), None)
        if other and _is_blocked(db, user.id, other.id):
            return {"type": "error", "detail": "You cannot send messages to this user"}

    db_message = create_room_message(db, room.id, user.id, message_data.content)

    if client_message_id:
        await websocket_conn.send_json({
            "type": "message.ack",
            "client_message_id": client_message_id,
            "message_id": db_message.id,
            "status": "sent",
        })

    await broadcast_room_event(room, {
        "type": "message.created",
        "id": db_message.id,
        "content": db_message.content,
        "timestamp": db_message.timestamp.isoformat(),
        "is_edited": db_message.is_edited,
        "edited_at": db_message.edited_at.isoformat() if db_message.edited_at else None,
        "user_id": user.id,
        "username": user.username,
        "room_id": db_message.room_id,
    })
    return None
