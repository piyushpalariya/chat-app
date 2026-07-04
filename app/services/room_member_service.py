from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db import models


def join_public_room(db: Session, room: models.Room, user: models.User) -> models.Room:
    if user not in room.members:
        room.members.append(user)
        db.commit()
        db.refresh(room)
    return room


def add_member_to_room(db: Session, room: models.Room, username: str) -> models.Room:
    user = db.query(models.User).filter_by(username=username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return join_public_room(db, room, user)


def remove_member_from_room(db: Session, room: models.Room, user_id: int) -> None:
    user = db.get(models.User, user_id)
    if user and user in room.members:
        room.members.remove(user)
        db.commit()
        db.refresh(room)
