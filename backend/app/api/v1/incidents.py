import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from app.api.deps import DbSession, get_current_user, require_role
from app.models import Deployment, Incident, IncidentStatus, Role, User
from app.schemas.incident import IncidentIn, IncidentOut, IncidentUpdate
from app.services.incidents import create_incident, update_incident

router = APIRouter(prefix="/incidents", tags=["incidents"],
                   dependencies=[Depends(get_current_user)])
Writer = Annotated[User, Depends(require_role(Role.ADMIN, Role.ENGINEER))]


def find(db: DbSession, incident_id: uuid.UUID) -> Incident:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(404, "Incident not found")
    return incident


def check_deployment(db: DbSession, deployment_id: uuid.UUID | None):
    if deployment_id and db.get(Deployment, deployment_id) is None:
        raise HTTPException(422, "Deployment not found")


@router.post("", response_model=IncidentOut, status_code=201)
def create(data: IncidentIn, db: DbSession, user: Writer):
    check_deployment(db, data.deployment_id)
    return create_incident(db, data, user)


@router.get("", response_model=list[IncidentOut])
def list_all(db: DbSession, status: IncidentStatus | None = None,
             limit: Annotated[int, Query(ge=1, le=100)] = 50,
             offset: Annotated[int, Query(ge=0)] = 0):
    query = select(Incident).order_by(Incident.started_at.desc(), Incident.id)
    if status:
        query = query.where(Incident.status == status)
    return db.scalars(query.limit(limit).offset(offset)).all()


@router.get("/{incident_id}", response_model=IncidentOut)
def get_one(incident_id: uuid.UUID, db: DbSession):
    return find(db, incident_id)


@router.patch("/{incident_id}", response_model=IncidentOut)
def update(incident_id: uuid.UUID, data: IncidentUpdate, db: DbSession, user: Writer):
    check_deployment(db, data.deployment_id)
    return update_incident(db, find(db, incident_id), data, user)
