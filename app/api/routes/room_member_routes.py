from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import models
from app import schemas
from app.core.security import get_current_user
from app.db.session import get_db
from app.api.dependencies import get_current_member_room
from app.services.room_member_service import (
    add_member_to_room,
    join_public_room,
    remove_member_from_room,
)

router = APIRouter(tags=["rooms"])


def _require_owner(room: models.Room, user: models.User, action: str) -> None:
    if room.is_private:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Private rooms cannot {action} members")
    if room.created_by_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Only the room owner can {action} members")


@router.post("/rooms/{room_id}/members", response_model=schemas.Room)
def add_room_member(
    member: schemas.RoomMemberCreate,
    room: models.Room = Depends(get_current_member_room),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_owner(room, current_user, "add")
    return add_member_to_room(db, room, member.username)


@router.delete("/rooms/{room_id}/members/{user_id}")
def remove_room_member(
    user_id: int,
    room: models.Room = Depends(get_current_member_room),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_owner(room, current_user, "remove")
    if room.created_by_id == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot remove the room owner")
    remove_member_from_room(db, room, user_id)
    return {"detail": "Member removed"}


@router.post("/rooms/{room_id}/join", response_model=schemas.Room)
def join_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    if room.is_private:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot join a private room")
    return join_public_room(db, room, current_user)


@router.delete("/rooms/{room_id}/leave", response_model=schemas.Room)
def leave_room(
    room: models.Room = Depends(get_current_member_room),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if len(room.members) <= 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot leave the last member in a room")
    remove_member_from_room(db, room, current_user.id)
    return room


@router.get("/rooms/{room_id}/members", response_model=list[schemas.User])
def get_room_members(
    room: models.Room = Depends(get_current_member_room),
):
    return room.members
