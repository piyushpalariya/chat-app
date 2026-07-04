import asyncio
import logging

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.db import models
from app import schemas
from app.realtime.connection_manager import manager, redis_connector
from app.realtime import websocket_handlers

router = APIRouter(tags=["websocket"])
logger = logging.getLogger(__name__)


async def _dispatch_event(websocket_conn, event_data, user, db):
    event_type = event_data.type

    if event_type == "ping":
        return await websocket_handlers.handle_ping(websocket_conn)
    if event_type in {"typing.start", "typing.stop"}:
        return await websocket_handlers.handle_typing(event_data, user, db)
    if event_type == "message.edit":
        return await websocket_handlers.handle_message_edit(event_data, user, db)
    if event_type == "room.read":
        return await websocket_handlers.handle_room_read(event_data, user, db)
    if event_type != "message.send":
        return {"type": "error", "detail": "Unsupported WebSocket event"}

    client_message_id = event_data.payload.get("client_message_id")
    message_data = schemas.MessageBase.model_validate(event_data.payload)
    return await websocket_handlers.handle_message_send(
        websocket_conn, message_data, client_message_id, user, db
    )


@router.websocket("/ws/{token}")
async def websocket_endpoint(websocket_conn: WebSocket, token: str, db: Session = Depends(get_db)):
    try:
        user = await get_current_user(token, db)
    except Exception:
        await websocket_conn.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(websocket_conn, user.id)

    user_rooms = db.query(models.Room).filter(models.Room.members.any(id=user.id)).all()
    redis_task = asyncio.create_task(redis_connector(user.id, [room.id for room in user_rooms]))

    try:
        while True:
            data = await websocket_conn.receive_text()

            try:
                event_data = schemas.WebSocketEvent.model_validate_json(data)
                error = await _dispatch_event(websocket_conn, event_data, user, db)
                if error:
                    await websocket_conn.send_json(error)
            except (ValidationError, ValueError, TypeError):
                try:
                    message_data = schemas.MessageBase.model_validate_json(data)
                    error = await websocket_handlers.handle_message_send(
                        websocket_conn, message_data, None, user, db
                    )
                    if error:
                        await websocket_conn.send_json(error)
                except ValidationError:
                    await websocket_conn.send_json({"type": "error", "detail": "Invalid message payload"})

    except WebSocketDisconnect:
        pass
    except Exception:
        logger.exception("WebSocket error for user %s", user.id)
    finally:
        manager.disconnect(websocket_conn, user.id)
        redis_task.cancel()
