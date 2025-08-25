from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import crud, models
from app.auth_dep import get_current_user
from app.auth_handler import create_access_token, get_password_hash
from app.deps import get_current_admin, get_db
from app.schemas import (GenericResponse, ResponseDetail, Token, UserCreate,
                         UserOut, UserRole, UserUpdate)

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post(
    "/admin/create-user",
    response_model=GenericResponse[UserOut],
)
def admin_create_user(user: UserCreate, role: str = "user", db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Only admins can create users with roles")

    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already exists")

    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
        role=role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return GenericResponse(
        detail=ResponseDetail(
            data=new_user,
            message="User created successfully!",
            statusCode=201
        )
    )


@router.post(
    "/signup",
    response_model=GenericResponse[UserOut],
)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    existing_admin = db.query(models.User).filter(models.User.role == "admin").first()
    assigned_role = "admin" if not existing_admin else "user"

    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
        role=assigned_role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return GenericResponse(
        detail=ResponseDetail(
            data=new_user,
            message="Signup successful!",
            statusCode=201
        )
    )


@router.post(
    "/login",
    response_model=Token,
    
)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form.username, form.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid Credentials")
    token = create_access_token({"sub": user.username})
    return Token(access_token=token, token_type="bearer")


@router.get(
    "/me",
    response_model=GenericResponse[UserOut],
    description="Returns the profile of the currently authenticated user."
)
def read_own_profile(current_user: models.User = Depends(get_current_user)):
    return GenericResponse(
        detail=ResponseDetail(
            data=current_user,
            message="Profile retrieved.",
            statusCode=200
        )
    )


@router.put(
    "/me",
    response_model=GenericResponse[UserOut],
    description="Update the currently logged-in user's profile."
)
def update_own_profile(
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    updated_user = crud.update_user(db, current_user, user_update)
    return GenericResponse(
        detail=ResponseDetail(
            data=updated_user,
            message="Profile updated.",
            statusCode=200
        )
    )


@router.get(
    "/all_users",
    response_model=GenericResponse[List[UserOut]],
    description="Retrieve a paginated list of users. Admin-only access."
)
def read_users(skip: int = 0, limit: int = 10, role: Optional[UserRole] = None,
               db: Session = Depends(get_db),
               _: models.User = Depends(get_current_admin)):
    users = crud.get_users(db, skip, limit, role)
    return GenericResponse(
        detail=ResponseDetail(
            data=users,
            message="Users retrieved.",
            statusCode=200
        )
    )


@router.get(
    "/{user_id}",
    response_model=GenericResponse[UserOut],
    description="Retrieve details of a specific user by their ID. Admin-only access."
)
def read_one_user(user_id: int, db: Session = Depends(get_db),
                  _: models.User = Depends(get_current_admin)):
    user = crud.get_one_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return GenericResponse(
        detail=ResponseDetail(
            data=user,
            message="User retrieved.",
            statusCode=200
        )
    )


@router.put(
    "/{user_id}",
    response_model=GenericResponse[UserOut],
    description="Update a user by their ID. Admin-only access."
)
def update_user(user_id: int, user_update: UserUpdate,
                db: Session = Depends(get_db),
                _: models.User = Depends(get_current_admin)):
    user = crud.get_one_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    updated = crud.update_user(db, user, user_update)
    return GenericResponse(
        detail=ResponseDetail(
            data=updated,
            message="User updated.",
            statusCode=200
        )
    )


@router.delete(
    "/{user_id}",
    response_model=GenericResponse[str],
    description="Delete a user by their ID. Admin-only access."
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin)
):
    if not user_id:
        raise HTTPException(status_code=404, detail="User ID required")

    if user_id == current_admin.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot delete your own account."
        )

    crud.delete_user(db, user_id)

    return GenericResponse(
        detail=ResponseDetail(
            data=f"User with ID {user_id} deleted.",
            message="User deleted.",
            statusCode=200
        )
    )

