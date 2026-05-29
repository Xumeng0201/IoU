from __future__ import annotations

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User


def get_current_user(
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None, alias="X-User-Id"),
) -> User:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="未登录")

    user = db.get(User, x_user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="无效用户")
    return user
