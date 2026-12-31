import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select

from app.api.deps import DbSession, get_current_user, require_role
from app.models import AuditLog, Deployment, Role, User
from app.schemas.deployment import DeploymentIn, DeploymentOut

router = APIRouter(prefix="/deployments", tags=["deployments"],
                   dependencies=[Depends(get_current_user)])
Writer = Annotated[User, Depends(require_role(Role.ADMIN, Role.ENGINEER))]


@router.post("", response_model=DeploymentOut, status_code=201)
def create(data: DeploymentIn, db: DbSession, user: Writer):
    item = Deployment(id=uuid.uuid4(), created_by=user.id, **data.model_dump(exclude={"changes"}),
                      changes=[c.model_dump(mode="json") for c in data.changes])
    db.add(item)
    db.add(AuditLog(actor_id=user.id, action="deployment.create",
                    entity_type="deployment", entity_id=str(item.id)))
    db.commit()
    return item


@router.get("", response_model=list[DeploymentOut])
def list_all(db: DbSession, limit: Annotated[int, Query(ge=1, le=100)] = 50):
    query = select(Deployment).order_by(Deployment.deployed_at.desc())
    return db.scalars(query.limit(limit)).all()
