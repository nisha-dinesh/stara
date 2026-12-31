import sys

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import AuditLog, Role, User

if len(sys.argv) != 2:
    sys.exit("Usage: python -m app.make_admin your@email.com")

with SessionLocal() as db:
    user = db.scalar(select(User).where(User.email == sys.argv[1].lower()))
    if user is None:
        sys.exit("No user with that email")
    user.role = Role.ADMIN
    db.add(AuditLog(actor_id=None, action="user.make_admin",
                    entity_type="user", entity_id=str(user.id)))
    db.commit()
    print("Done")
