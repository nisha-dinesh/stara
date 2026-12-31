from alembic import context

from app import models  # noqa: F401  (loads the tables)
from app.db.base import Base
from app.db.session import engine

if context.is_offline_mode():
    raise RuntimeError("Offline migrations are not supported")

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
