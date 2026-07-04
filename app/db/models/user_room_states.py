from sqlalchemy import Column, DateTime, ForeignKey, Integer
from app.db.session import Base


class UserRoomState(Base):
    __tablename__ = "user_room_states"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), primary_key=True)
    cleared_at = Column(DateTime, nullable=True)
    hidden_at = Column(DateTime, nullable=True)
