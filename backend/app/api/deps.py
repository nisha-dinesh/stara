import uuid
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import read_token
from app.db.session import get_db
from app.models import Role, User

oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(token: Annotated[str, Depends(oauth2)], db: DbSession) -> User:
    error = HTTPException(401, "Not logged in", headers={"WWW-Authenticate": "Bearer"})
    try:
        user_id = uuid.UUID(read_token(token))
    except (jwt.InvalidTokenError, ValueError):
        raise error
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise error
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: Role):
    def check(user: CurrentUser) -> User:
        if user.role not in roles:
            raise HTTPException(403, "You do not have permission")
        return user

    return check
