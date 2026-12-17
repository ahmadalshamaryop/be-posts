from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.enums import Role, UserStatus
from app.core.security import decode_access_token
from app.model.usersModel import Users

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> Users:
    token = credentials.credentials

    error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = decode_access_token(token)
    except (jwt.InvalidTokenError, ValueError):
        raise error

    user = db.get(Users, user_id)
    if user is None:
        raise error

    if user.status != UserStatus.APPROVED:
        raise HTTPException(status_code=403, detail="Account is not approved")

    return user


CurrentUser = Annotated[Users, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> Users:
    if user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")

    return user


AdminUser = Annotated[Users, Depends(require_admin)]
