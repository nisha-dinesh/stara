import sys
from getpass import getpass

from sqlalchemy import select

from app.core.security import hasher
from app.db.session import SessionLocal
from app.models import AuditLog, User

with SessionLocal() as db:
    email = input("Email: ").strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        sys.exit("No user with that email")
    password = getpass("New password (12 to 128 characters): ")
    if not 12 <= len(password) <= 128:
        sys.exit("Wrong length, nothing changed")
    if password != getpass("Type it again: "):
        sys.exit("They do not match, nothing changed")
    user.password_hash = hasher.hash(password)
    db.add(AuditLog(actor_id=None, action="user.reset_password",
                    entity_type="user", entity_id=str(user.id)))
    db.commit()
    print("Password changed")
