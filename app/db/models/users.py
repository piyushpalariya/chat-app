from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base
from app.db.models.associations import room_members


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String)
    is_active: Mapped[bool] = mapped_column(default=True)

    messages: Mapped[list[Message]] = relationship(back_populates="sender")
    rooms: Mapped[list[Room]] = relationship(secondary=room_members, back_populates="members")
    read_receipts: Mapped[list[MessageReadReceipt]] = relationship(back_populates="user")
    blocks_made: Mapped[list[Block]] = relationship(foreign_keys="Block.blocker_id", back_populates="blocker")
    blocks_received: Mapped[list[Block]] = relationship(foreign_keys="Block.blocked_id", back_populates="blocked")
