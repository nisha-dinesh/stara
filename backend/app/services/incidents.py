import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import AuditLog, Incident, IncidentStatus, User
from app.schemas.incident import IncidentIn, IncidentUpdate


def _audit(db: Session, user: User, action: str, incident: Incident) -> None:
    db.add(AuditLog(actor_id=user.id, action=action,
                    entity_type="incident", entity_id=str(incident.id)))


def create_incident(db: Session, data: IncidentIn, user: User) -> Incident:
    incident = Incident(id=uuid.uuid4(), created_by=user.id, **data.model_dump())
    db.add(incident)
    _audit(db, user, "incident.create", incident)
    db.commit()
    return incident


def update_incident(db: Session, incident: Incident,
                    data: IncidentUpdate, user: User) -> Incident:
    if data.deployment_id:
        incident.deployment_id = data.deployment_id
    if data.severity:
        incident.severity = data.severity
    if data.status:
        incident.status = data.status
        if data.status == IncidentStatus.RESOLVED:
            incident.resolved_at = incident.resolved_at or datetime.now(UTC)
        else:
            incident.resolved_at = None
    _audit(db, user, "incident.update", incident)
    db.commit()
    return incident
