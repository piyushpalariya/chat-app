import json
import logging

import redis.asyncio as redis

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

class RedisManager:
    def __init__(self):
        self.redis = None

    @property
    def enabled(self) -> bool:
        return self.redis is not None

    async def connect(self):
        if not settings.redis_enabled:
            return
        try:
            self.redis = redis.from_url(settings.redis_url, decode_responses=True)
            await self.redis.ping()
        except Exception as exc:
            self.redis = None
            logger.warning(
                "Redis is unavailable at %s; continuing with local WebSocket delivery. Details: %s",
                settings.redis_url,
                exc,
            )

    async def disconnect(self):
        if self.redis:
            await self.redis.close()
            self.redis = None

    async def publish(self, channel: str, message: dict):
        if self.redis:
            await self.redis.publish(channel, json.dumps(message))

redis_manager = RedisManager()
