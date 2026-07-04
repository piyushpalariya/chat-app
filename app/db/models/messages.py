from datetime import UTC, datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship
from app.db.session import Base


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)
    content = Column(String, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(UTC))
    edited_at = Column(DateTime, nullable=True)
    is_edited = Column(Boolean, default=False, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)

    sender = relationship("User", back_populates="messages")
    room = relationship("Room", back_populates="messages")
    read_receipts = relationship("MessageReadReceipt", back_populates="message", cascade="all, delete-orphan")

    @property
    def read_by(self):
        return [r.user for r in self.read_receipts]


class MessageReadReceipt(Base):
    __tablename__ = "message_read_receipts"

    id = Column(Integer, primary_key=True)
    message_id = Column(Integer, ForeignKey("messages.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    read_at = Column(DateTime, default=lambda: datetime.now(UTC))

    message = relationship("Message", back_populates="read_receipts")
    user = relationship("User", back_populates="read_receipts")

    __table_args__ = (UniqueConstraint("message_id", "user_id", name="uq_message_user_read"),)


Index("ix_messages_room_timestamp", Message.room_id, Message.timestamp)
