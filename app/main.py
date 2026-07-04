import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from app.realtime.redis_manager import redis_manager
from app.realtime.connection_manager import manager
from app.db.session import engine
from app.db.models import Base
from app.core.config import get_settings
from app.api.routes import (
    auth_routes,
    block_routes,
    message_routes,
    room_routes,
    room_member_routes,
    websocket_routes,
)

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    await redis_manager.connect()
    yield
    await redis_manager.disconnect()


app = FastAPI(title=get_settings().app_name, lifespan=lifespan)


@app.middleware("http")
async def no_cache_js(request: Request, call_next):
    response: Response = await call_next(request)
    if request.url.path.startswith("/static/js/"):
        response.headers["Cache-Control"] = "no-store"
    return response


app.mount("/static", StaticFiles(directory="static"), name="static")

for router in (
    auth_routes,
    block_routes,
    room_routes,
    room_member_routes,
    message_routes,
    websocket_routes,
):
    app.include_router(router.router)


@app.get("/")
def root():
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "database": "ok",
        "redis": "enabled" if redis_manager.enabled else "disabled",
        "online_users": manager.online_user_ids(),
    }
