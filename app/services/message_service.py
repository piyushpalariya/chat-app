import asyncio
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.db import models
from app.realtime.broadcasting import broadcast_room_event
from app.core.config import get_settings


def fetch_room_messages(
    db: Session,
    room_id: int,
    user_id: int,
    *,
    before: int | None = None,
    limit: int | None = None,
    search: str | None = None,
) -> list[models.Message]:
    settings = get_settings()
    query = (
        db.query(models.Message)
        .options(joinedload(models.Message.read_receipts).joinedload(models.MessageReadReceipt.user))
        .filter_by(room_id=room_id)
    )
    if before is not None:
        query = query.filter(models.Message.id < before)
    if search:
        query = query.filter(models.Message.content.contains(search))

    user_room_state = (
        db.query(models.UserRoomState)
        .filter_by(user_id=user_id, room_id=room_id)
        .first()
    )
    if user_room_state and user_room_state.cleared_at:
        query = query.filter(models.Message.timestamp > user_room_state.cleared_at)

    limit = limit or settings.message_history_limit
    messages = query.order_by(models.Message.id.desc()).limit(limit).all()
    return messages[::-1]


def edit_message(db: Session, message_id: int, user_id: int, content: str) -> models.Message:
    message = db.query(models.Message).filter_by(id=message_id).first()
    if not message:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    if message.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to edit this message")
    cutoff = message.timestamp.replace(tzinfo=UTC) + timedelta(minutes=1)
    if datetime.now(UTC) > cutoff:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Message can only be edited within 1 minute")
    message.content = content
    message.is_edited = True
    message.edited_at = datetime.now(UTC)
    db.commit()
    db.refresh(message)
    return message


def broadcast_message_updated(message: models.Message) -> None:
    asyncio.create_task(broadcast_room_event(message.room, {
        "type": "message.updated",
        "id": message.id,
        "content": message.content,
        "is_edited": True,
        "edited_at": message.edited_at.isoformat(),
        "room_id": message.room_id,
    }))


def mark_messages_read(db: Session, room: models.Room, user: models.User) -> list[int]:
    unread = (
        db.query(models.Message)
        .filter_by(room_id=room.id)
        .filter(~models.Message.read_receipts.any(models.MessageReadReceipt.user_id == user.id))
        .all()
    )
    read_ids = [msg.id for msg in unread]
    db.add_all([
        models.MessageReadReceipt(message_id=msg_id, user_id=user.id)
        for msg_id in read_ids
    ])
    db.commit()
    return read_ids


def broadcast_room_read(room: models.Room, user: models.User, read_ids: list[int]) -> None:
    if read_ids:
        asyncio.create_task(broadcast_room_event(room, {
            "type": "room.read",
            "room_id": room.id,
            "user_id": user.id,
            "username": user.username,
            "read_message_ids": read_ids,
        }))


def create_room_message(db: Session, room_id: int, user_id: int, content: str) -> models.Message:
    db_message = models.Message(
        content=content,
        room_id=room_id,
        user_id=user_id,
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)

    db.query(models.UserRoomState).filter_by(room_id=room_id).filter(
        models.UserRoomState.hidden_at.isnot(None)
    ).update({"hidden_at": None})
    db.commit()

    return db_message
