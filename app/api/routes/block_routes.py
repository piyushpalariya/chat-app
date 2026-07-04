from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import models
from app import schemas
from app.core.security import get_current_user
from app.db.session import get_db
from app.services.block_service import create_user_block, delete_user_block

router = APIRouter(tags=["blocks"])


@router.post("/blocks")
def create_block(
    block: schemas.BlockCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    create_user_block(db, current_user.id, block.blocked_username)
    return {"detail": "Blocked"}


@router.delete("/blocks/{blocked_user_id}")
def delete_block(
    blocked_user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    delete_user_block(db, current_user.id, blocked_user_id)
    return {"detail": "Unblocked"}
