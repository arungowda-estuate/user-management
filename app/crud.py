import traceback
from typing import Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth_handler import get_password_hash, verify_password
from app.logger import log_error, log_success


def create_user(db: Session, user: schemas.UserCreate):
    try:
        existing_admin = db.query(models.User).filter(models.User.role == "admin").first()
        role = "admin" if not existing_admin else "user"

        hashed_password = get_password_hash(user.password)
        db_user = models.User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
            role=role
        )

        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        log_success(f"User '{db_user.username}' created with role '{db_user.role}'")
        return db_user

    except Exception as e:
        traceback.print_exc()
        log_error(f"Error while creating user: {e}")
        raise HTTPException(status_code=500, detail="Failed to create user")


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if user and verify_password(password, user.hashed_password):
        log_success(f"User '{username}' logged in")
        return user
    log_error(f"Failed login attempt for username '{username}'")
    return None


def get_users(db: Session, skip: int = 0, limit: int = 10, role: Optional[str] = None):
    query = db.query(models.User)
    if role:
        query = query.filter(models.User.role == role)
    return query.offset(skip).limit(limit).all()


def get_one_user(db: Session, user_id: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        log_error(f"User not found with ID {user_id}")
    return user


def update_user(db: Session, current_user: models.User, user_update: schemas.UserUpdate):
    db_user = db.query(models.User).filter(models.User.id == current_user.id).first()

    if not db_user:
        log_error(f"User ID {current_user.id} not found.")
        raise HTTPException(status_code=404, detail="User not found")

    if user_update.username is not None:
        setattr(db_user, "username", user_update.username)
    if user_update.email is not None:
        setattr(db_user, "email", user_update.email)
    if user_update.password is not None:
        setattr(db_user,"hashed_password",user_update.password)

    db.commit()
    db.refresh(db_user)
    log_success(f"User '{db_user.username}' updated successfully")
    return db_user


def delete_user(db: Session, user_id: int):
    user = get_one_user(db, user_id)
    if not user:
        log_error(f"User not found with ID {user_id}")
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    log_success(f"User ID {user_id} deleted successfully")
    return {"message": f"User ID {user_id} deleted successfully"}
