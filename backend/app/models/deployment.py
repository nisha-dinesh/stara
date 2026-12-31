import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, false, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Deployment(Base):
    __tablename__ = "deployments"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    service: Mapped[str] = mapped_column(String(100), index=True)
    environment: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20))
    commit_sha: Mapped[str] = mapped_column(String(40))
    committed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deployed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    changes: Mapped[list] = mapped_column(JSON, default=list, server_default=text("'[]'"))
    is_rework: Mapped[bool] = mapped_column(default=False, server_default=false())
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
