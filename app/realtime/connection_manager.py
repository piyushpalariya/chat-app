import json
import logging

from fastapi import WebSocket

from app.realtime.redis_manager import redis_manager

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        self.active_connections.setdefault(user_id, []).append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: int):
        conns = self.active_connections.get(user_id, [])
        if websocket not in conns:
            return
        conns.remove(websocket)
        if not conns:
            del self.active_connections[user_id]

    async def send_personal_message(self, message: dict, user_id: int):
        for connection in self.active_connections.get(user_id, []):
            await connection.send_json(message)

    async def broadcast_to_room(self, room_id: int, message: dict, user_ids: list[int] | None = None):
        if redis_manager.enabled:
            await redis_manager.publish(f"room_{room_id}", message)
        elif user_ids:
            await self.broadcast_local(user_ids, message)

    async def broadcast_local(self, user_ids: list[int], message: dict):
        for user_id in user_ids:
            await self.send_personal_message(message, user_id)

    def online_user_ids(self) -> list[int]:
        return list(self.active_connections.keys())


manager = ConnectionManager()


async def redis_connector(user_id: int, room_ids: list[int]):
    if redis_manager.redis is None:
        await redis_manager.connect()
    redis = redis_manager.redis
    if redis is None:
        return

    pubsub = redis.pubsub()
    channels = [f"room_{rid}" for rid in room_ids] + [f"user_{user_id}"]

    await pubsub.subscribe(*channels)

    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                await manager.send_personal_message(json.loads(message["data"]), user_id)
    except Exception:
        logger.exception("Redis listener failed for user %s", user_id)
    finally:
        await pubsub.unsubscribe(*channels)
