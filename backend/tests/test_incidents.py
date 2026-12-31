import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.models import AuditLog, Role, User

URL = "/api/v1/incidents"


def header(client, db, role):
    email = f"{uuid.uuid4().hex}@example.com"
    password = "a-long-test-password"
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    db.scalar(select(User).where(User.email == email)).role = role
    db.commit()
    token = client.post("/api/v1/auth/login",
                        data={"username": email, "password": password}).json()
    return {"Authorization": f"Bearer {token['access_token']}"}


def sample():
    started = datetime.now(UTC) - timedelta(minutes=5)
    return {"title": "Login is down", "service": "auth",
            "severity": "sev1", "started_at": started.isoformat()}


def test_needs_login(client):
    assert client.get(URL).status_code == 401


def test_viewer_cannot_create(client, db):
    headers = header(client, db, Role.VIEWER)
    assert client.post(URL, json=sample(), headers=headers).status_code == 403


def test_engineer_creates_and_resolves(client, db):
    headers = header(client, db, Role.ENGINEER)
    created = client.post(URL, json=sample(), headers=headers)
    assert created.status_code == 201
    incident_id = created.json()["id"]
    updated = client.patch(f"{URL}/{incident_id}",
                           json={"status": "resolved"}, headers=headers)
    assert updated.json()["resolved_at"] is not None
    logs = db.scalars(select(AuditLog).where(AuditLog.entity_id == incident_id)).all()
    assert {log.action for log in logs} == {"incident.create", "incident.update"}


def test_rejects_bad_input(client, db):
    headers = header(client, db, Role.ENGINEER)
    bad = sample() | {"severity": "huge"}
    assert client.post(URL, json=bad, headers=headers).status_code == 422
    future = sample() | {"started_at": "2999-01-01T00:00:00Z"}
    assert client.post(URL, json=future, headers=headers).status_code == 422
