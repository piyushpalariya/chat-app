from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db import models
from app.services.room_state_service import set_room_hidden


def get_or_create_private_room(
    db: Session, current_user: models.User, recipient_username: str
) -> models.Room:
    recipient = db.query(models.User).filter_by(username=recipient_username).first()
    if recipient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipient not found")
    if recipient.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot create a private chat with yourself"
        )

    existing_rooms = (
        db.query(models.Room)
        .filter(models.Room.is_private.is_(True))
        .filter(models.Room.members.any(id=current_user.id))
        .filter(models.Room.members.any(id=recipient.id))
        .all()
    )
    for room in existing_rooms:
        if len(room.members) == 2:
            set_room_hidden(db, current_user.id, room.id, hidden=False)
            return room

    db_room = models.Room(
        name=f"{current_user.username} & {recipient.username}",
        is_private=True,
        created_by_id=current_user.id,
    )
    db_room.members.extend([current_user, recipient])
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room
