from sqlalchemy import desc, func, or_
from sqlalchemy.orm import Session, joinedload

from app.db import models


def fetch_user_rooms(db: Session, user: models.User) -> list[models.Room]:
    last_msg_ts = (
        db.query(
            models.Message.room_id,
            func.max(models.Message.timestamp).label("last_message_at"),
        )
        .group_by(models.Message.room_id)
        .subquery()
    )
    hidden = (
        db.query(models.UserRoomState.room_id)
        .filter_by(user_id=user.id)
        .filter(models.UserRoomState.hidden_at.isnot(None))
        .subquery()
    )
    rooms = (
        db.query(models.Room)
        .filter(models.Room.members.any(id=user.id))
        .filter(~models.Room.id.in_(hidden))
        .options(joinedload(models.Room.members))
        .outerjoin(last_msg_ts, models.Room.id == last_msg_ts.c.room_id)
        .order_by(desc(func.coalesce(last_msg_ts.c.last_message_at, models.Room.created_at)))
        .all()
    )

    if not rooms:
        return rooms

    room_ids = [r.id for r in rooms]

    latest_msg = (
        db.query(
            models.Message.room_id,
            func.max(models.Message.id).label("last_message_id"),
        )
        .filter(models.Message.room_id.in_(room_ids))
        .group_by(models.Message.room_id)
        .subquery()
    )
    messages = (
        db.query(models.Message)
        .join(latest_msg, models.Message.id == latest_msg.c.last_message_id)
        .options(joinedload(models.Message.sender))
        .all()
    )
    msg_map = {m.room_id: m for m in messages}

    states = (
        db.query(models.UserRoomState)
        .filter_by(user_id=user.id)
        .filter(models.UserRoomState.room_id.in_(room_ids))
        .all()
    )
    cleared_map = {s.room_id: s.cleared_at for s in states if s.cleared_at}

    other_ids = {
        room.id: other.id
        for room in rooms
        if room.is_private
        for other in [next((m for m in room.members if m.id != user.id), None)]
        if other
    }

    i_blocked = set()
    they_blocked_me = set()
    if other_ids:
        others = list(other_ids.values())
        blocks = (
            db.query(models.Block)
            .filter(
                or_(
                    (models.Block.blocker_id == user.id) & (models.Block.blocked_id.in_(others)),
                    (models.Block.blocked_id == user.id) & (models.Block.blocker_id.in_(others)),
                )
            )
            .all()
        )
        for b in blocks:
            if b.blocker_id == user.id:
                i_blocked.add(b.blocked_id)
            else:
                they_blocked_me.add(b.blocker_id)

    for room in rooms:
        msg = msg_map.get(room.id)
        cleared_at = cleared_map.get(room.id)
        if msg and cleared_at and msg.timestamp <= cleared_at:
            room.last_message = None
            room.last_message_sender = None
        else:
            room.last_message = msg.content if msg else None
            room.last_message_sender = msg.sender.username if msg else None
        room.is_owner = room.created_by_id == user.id
        other_id = other_ids.get(room.id)
        room.is_blocked = other_id in i_blocked
        room.am_blocked = other_id in they_blocked_me

    return rooms
