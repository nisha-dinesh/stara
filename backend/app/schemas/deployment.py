import uuid
from datetime import UTC, datetime
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid")

    commit_sha: str = Field(pattern=r"^[0-9a-f]{7,40}$")
    committed_at: AwareDatetime


class DeploymentIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    service: str = Field(min_length=1, max_length=100)
    environment: Literal["staging", "production"]
    status: Literal["success", "failed"]
    commit_sha: str = Field(pattern=r"^[0-9a-f]{7,40}$")
    committed_at: AwareDatetime
    deployed_at: AwareDatetime

    changes: list[Change] = Field(default_factory=list, max_length=500)
    is_rework: bool = False

    @model_validator(mode="after")
    def check_times(self):
        if any(c.committed_at > self.deployed_at for c in self.changes):
            raise ValueError("A change is newer than its deployment")
        if not self.committed_at <= self.deployed_at <= datetime.now(UTC):
            raise ValueError("Times must be in order and not in the future")
        return self


class DeploymentOut(DeploymentIn):
    model_config = ConfigDict(from_attributes=True, extra="ignore")

    id: uuid.UUID

    changes: list[Change] = Field(default_factory=list, max_length=500)
    is_rework: bool = False

    @model_validator(mode="after")
    def check_times(self):
        return self
