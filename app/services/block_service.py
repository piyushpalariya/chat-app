from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db import models


def create_user_block(db: Session, blocker_id: int, blocked_username: str) -> None:
    user_to_block = db.query(models.User).filter_by(username=blocked_username).first()
    if not user_to_block:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user_to_block.id == blocker_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot block yourself")
    if db.query(models.Block).filter_by(blocker_id=blocker_id, blocked_id=user_to_block.id).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already blocked")

    db.add(models.Block(blocker_id=blocker_id, blocked_id=user_to_block.id))
    db.commit()


def delete_user_block(db: Session, blocker_id: int, blocked_user_id: int) -> None:
    block = db.query(models.Block).filter_by(blocker_id=blocker_id, blocked_id=blocked_user_id).first()
    if not block:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Block not found")
    db.delete(block)
    db.commit()
