from typing import Any

from fastapi import Depends, HTTPException

from app import database
from app.auth_dep import get_current_user
from app.models import User


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_admin(current_user: User = Depends(get_current_user)):
    if str(current_user.role) != "admin":
        raise HTTPException(status_code=403, detail="Admin previlages needed")
    return current_user