from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.api.deps import DbSession, require_role
from app.models import Role, User
from app.schemas.auth import UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserOut],
            dependencies=[Depends(require_role(Role.ADMIN))])
def list_users(db: DbSession):
    return db.scalars(select(User).order_by(User.created_at).limit(100)).all()
