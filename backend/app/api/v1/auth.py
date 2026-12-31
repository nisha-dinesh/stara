from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.deps import CurrentUser, DbSession
from app.core.rate_limit import limit_login, limit_register
from app.core.security import DUMMY_HASH, create_token, hasher
from app.models import AuditLog, User
from app.schemas.auth import RegisterIn, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201, dependencies=[Depends(limit_register)])
def register(data: RegisterIn, db: DbSession):
    user = User(email=data.email.lower(), password_hash=hasher.hash(data.password))
    try:
        db.add(user)
        db.flush()
        db.add(AuditLog(actor_id=user.id, action="user.register",
                        entity_type="user", entity_id=str(user.id)))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email is already registered")
    return user


@router.post("/login", response_model=TokenOut, dependencies=[Depends(limit_login)])
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession):
    user = db.scalar(select(User).where(User.email == form.username.lower()))
    stored = user.password_hash if user else DUMMY_HASH
    ok = len(form.password) <= 128 and hasher.verify(form.password, stored)
    if user is None or not ok or not user.is_active:
        raise HTTPException(401, "Wrong email or password")
    return TokenOut(access_token=create_token(str(user.id)))


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user

