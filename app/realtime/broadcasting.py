from app.db.models import Room
from app.realtime.connection_manager import manager


async def broadcast_room_event(room: Room, event: dict):
    await manager.broadcast_to_room(room.id, event, [member.id for member in room.members])
