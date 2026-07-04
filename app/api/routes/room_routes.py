from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import models
from app import schemas
from app.core.security import get_current_user
from app.db.session import get_db
from app.api.dependencies import get_current_member_room
from app.services.room_query_service import fetch_user_rooms
from app.services.private_room_service import get_or_create_private_room
from app.services.room_state_service import set_room_deleted, set_room_cleared

router = APIRouter(tags=["rooms"])


@router.get("/rooms", response_model=list[schemas.Room])
def get_rooms(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return fetch_user_rooms(db, current_user)


@router.post("/rooms", response_model=schemas.Room)
def create_room(
    room: schemas.RoomBase,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if room.is_private:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Use the private room endpoint")
    db_room = models.Room(name=room.name, is_private=room.is_private, created_by_id=current_user.id)
    db_room.members.append(current_user)
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room


@router.post("/rooms/private", response_model=schemas.Room)
def create_private_room(
    room: schemas.PrivateRoomCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return get_or_create_private_room(db, current_user, room.recipient_username)


@router.delete("/rooms/{room_id}")
def delete_room(
    room_id: int,
    room: models.Room = Depends(get_current_member_room),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not room.is_private and room.created_by_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Group owners must use the group delete endpoint")
    set_room_deleted(db, current_user.id, room_id)
    return {"detail": "Room deleted"}


@router.delete("/rooms/{room_id}/group")
def delete_group(
    room: models.Room = Depends(get_current_member_room),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if room.is_private:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Use the room delete endpoint for private chats")
    if room.created_by_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the room owner can delete the group")
    db.delete(room)
    db.commit()
    return {"detail": "Group deleted"}


@router.post("/rooms/{room_id}/clear")
def clear_room(
    room_id: int,
    room: models.Room = Depends(get_current_member_room),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    set_room_cleared(db, current_user.id, room_id)
    return {"detail": "Messages cleared"}
