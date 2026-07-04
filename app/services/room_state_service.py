from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.db import models


def _get_or_create_user_room_state(db: Session, user_id: int, room_id: int) -> models.UserRoomState:
    state = db.get(models.UserRoomState, (user_id, room_id))
    if not state:
        state = models.UserRoomState(user_id=user_id, room_id=room_id)
        db.add(state)
    return state


def set_room_hidden(db: Session, user_id: int, room_id: int, *, hidden: bool = True) -> None:
    state = _get_or_create_user_room_state(db, user_id, room_id)
    state.hidden_at = datetime.now(UTC) if hidden else None
    db.commit()


def set_room_deleted(db: Session, user_id: int, room_id: int) -> None:
    state = _get_or_create_user_room_state(db, user_id, room_id)
    now = datetime.now(UTC)
    state.hidden_at = now
    state.cleared_at = now
    db.commit()


def set_room_cleared(db: Session, user_id: int, room_id: int) -> None:
    state = _get_or_create_user_room_state(db, user_id, room_id)
    state.cleared_at = datetime.now(UTC)
    db.commit()
