from datetime import UTC, datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.db.models.associations import room_members


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True)
    name = Column(String, index=True, nullable=False)
    is_private = Column(Boolean, default=False, nullable=False)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))

    created_by = relationship("User", foreign_keys=[created_by_id])
    messages = relationship("Message", back_populates="room")
    members = relationship("User", secondary=room_members, back_populates="rooms")
