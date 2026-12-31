import uuid
from datetime import UTC, datetime

from pydantic import (AwareDatetime, BaseModel, ConfigDict, Field,
                      field_validator, model_validator)

from app.models import IncidentStatus, Severity


class IncidentIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=5000)
    service: str = Field(min_length=1, max_length=100)
    severity: Severity
    started_at: AwareDatetime
    deployment_id: uuid.UUID | None = None

    @field_validator("started_at")
    @classmethod
    def not_in_future(cls, value: datetime) -> datetime:
        if value > datetime.now(UTC):
            raise ValueError("started_at cannot be in the future")
        return value


class IncidentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: IncidentStatus | None = None
    severity: Severity | None = None
    deployment_id: uuid.UUID | None = None

    @model_validator(mode="after")
    def needs_a_change(self):
        if not (self.status or self.severity or self.deployment_id):
            raise ValueError("Send a status or a severity")
        return self


class IncidentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    service: str
    severity: Severity
    status: IncidentStatus
    started_at: datetime
    resolved_at: datetime | None
    deployment_id: uuid.UUID | None
    created_at: datetime
