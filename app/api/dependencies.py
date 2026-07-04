from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.models import Room, User
from app.db.session import get_db


def get_current_member_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Room:
    room = db.query(Room).filter(Room.id == room_id).first()
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    if not any(member.id == current_user.id for member in room.members):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Room access denied")
    return room
