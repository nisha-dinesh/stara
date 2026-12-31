from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select

from app.api.deps import DbSession, get_current_user
from app.models import Deployment, Incident
from app.services.dora import calculate

router = APIRouter(prefix="/metrics", tags=["metrics"],
                   dependencies=[Depends(get_current_user)])


@router.get("/dora")
def dora(db: DbSession,
         days: Annotated[int, Query(ge=7, le=365)] = 30,
         service: Annotated[str | None, Query(max_length=100)] = None):
    since = datetime.now(UTC) - timedelta(days=days)
    query = select(Deployment).where(Deployment.environment == "production")
    if service:
        query = query.where(Deployment.service == service)
    deployments = db.scalars(query).all()
    ids = [d.id for d in deployments]
    incidents = db.scalars(
        select(Incident).where(Incident.deployment_id.in_(ids))).all()
    return calculate(deployments, incidents, days, since)
