from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.orm import Session

from app.core.auth import AdminUser, CurrentUser, require_admin
from app.core.dependencies import get_db
from app.core.enums import Role, UserStatus
from app.schemas.userSchema import UserRead, UserSelfUpdate, UserUpdate
from app.services.usersService import (
    delete_user,
    find_user_by_id,
    get_all_users,
    set_user_status,
    update_user,
)

router = APIRouter(prefix="/users", tags=["Users"])
DB = Annotated[Session, Depends(get_db)]


@router.get("/me", response_model=UserRead)
def read_me(current: CurrentUser):

    return current


@router.patch("/me", response_model=UserRead)
def edit_me(data: UserSelfUpdate, current: CurrentUser, db: DB):
    return update_user(db, current.id, data)


@router.get("/{user_id}", response_model=UserRead)
def get_one_user(user_id: int, current: CurrentUser, db: DB):
    if current.role != Role.ADMIN and current.id != user_id:
        raise HTTPException(status_code=403, detail="Not allowed")
    
    return find_user_by_id(db, user_id)


# ---- admin only ----

@router.patch("/{user_id}", response_model=UserRead, dependencies=[Depends(require_admin)])
def edit_user(user_id: int, data: UserUpdate, db: DB):
    
    return update_user(db, user_id, data)


@router.get("/", response_model=list[UserRead], dependencies=[Depends(require_admin)])
def read_users(db: DB, role: Role | None = None):
    return get_all_users(db, role=role)

@router.post("/{user_id}/approve", response_model=UserRead, dependencies=[Depends(require_admin)])
def approve_user(user_id: int, db: DB):
    return set_user_status(db, user_id, UserStatus.APPROVED)


@router.post("/{user_id}/reject", response_model=UserRead)
def reject_user(user_id: int, admin: AdminUser, db: DB):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You can't reject yourself")
    
    return set_user_status(db, user_id, UserStatus.REJECTED)


@router.delete("/{user_id}", status_code=204, dependencies=[Depends(require_admin)])
def remove_user(user_id: int, db: DB):

    delete_user(db, user_id)