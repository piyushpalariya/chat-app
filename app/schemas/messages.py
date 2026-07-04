from datetime import datetime
from pydantic import BaseModel, Field
from app.schemas.base import _ORMBase, User


class MessageBase(BaseModel):
    content: str = Field(min_length=1, max_length=2000)
    room_id: int


class Message(MessageBase, _ORMBase):
    id: int
    timestamp: datetime
    edited_at: datetime | None = None
    is_edited: bool = False
    user_id: int
    sender: User
    read_by: list[User] = Field(default_factory=list)


class MessageEdit(BaseModel):
    content: str = Field(min_length=1, max_length=2000)
