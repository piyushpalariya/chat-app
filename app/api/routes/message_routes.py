from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import models
from app import schemas
from app.core.security import get_current_user
from app.db.session import get_db
from app.api.dependencies import get_current_member_room
from app.services.message_service import (
    broadcast_message_updated,
    broadcast_room_read,
    edit_message,
    fetch_room_messages,
    mark_messages_read,
)

router = APIRouter(tags=["messages"])


@router.get("/rooms/{room_id}/messages", response_model=list[schemas.Message])
def get_room_messages(
    room_id: int,
    before: int | None = Query(default=None, gt=0),
    limit: int = Query(default=None, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1, max_length=100),
    room: models.Room = Depends(get_current_member_room),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return fetch_room_messages(db, room_id, current_user.id, before=before, limit=limit, search=search)


@router.put("/messages/{message_id}", response_model=schemas.Message)
def update_message(
    message_id: int,
    payload: schemas.MessageEdit,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    message = edit_message(db, message_id, current_user.id, payload.content)
    broadcast_message_updated(message)
    return message


@router.post("/rooms/{room_id}/read")
def mark_room_read(
    room: models.Room = Depends(get_current_member_room),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    read_ids = mark_messages_read(db, room, current_user)
    broadcast_room_read(room, current_user, read_ids)
    return {"read_count": len(read_ids), "read_message_ids": read_ids}
