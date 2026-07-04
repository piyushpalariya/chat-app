from datetime import datetime
from pydantic import Field
from app.schemas.base import _ORMBase, User


class RoomBase(_ORMBase):
    name: str = Field(min_length=1, max_length=100)
    is_private: bool = False


class PrivateRoomCreate(_ORMBase):
    recipient_username: str = Field(min_length=3, max_length=50)


class RoomMemberCreate(_ORMBase):
    username: str = Field(min_length=3, max_length=50)


class Room(RoomBase):
    id: int
    created_at: datetime
    created_by: User | None = None
    members: list[User] = Field(default_factory=list)
    last_message: str | None = None
    last_message_sender: str | None = None
    is_blocked: bool = False
    am_blocked: bool = False
    is_owner: bool = False
