import uuid

import pytest
from sqlalchemy import select

from app.models import AuditLog, Role, User

PASSWORD = "a-long-test-password"


@pytest.fixture
def email():
    return f"{uuid.uuid4().hex}@example.com"


def register(client, email):
    return client.post("/api/v1/auth/register",
                       json={"email": email, "password": PASSWORD})


def login(client, email, password=PASSWORD):
    return client.post("/api/v1/auth/login",
                       data={"username": email, "password": password})


def auth_header(client, email):
    return {"Authorization": f"Bearer {login(client, email).json()['access_token']}"}


def test_register_makes_viewer_and_audit_log(client, db, email):
    response = register(client, email)
    assert response.status_code == 201
    assert response.json()["role"] == "viewer"
    user_id = response.json()["id"]
    assert db.scalar(select(AuditLog).where(AuditLog.entity_id == user_id))
    assert db.get(User, uuid.UUID(user_id)).password_hash != PASSWORD


def test_register_rejects_bad_input(client, email):
    short = {"email": email, "password": "short"}
    sneaky = {"email": email, "password": PASSWORD, "role": "admin"}
    assert client.post("/api/v1/auth/register", json=short).status_code == 422
    assert client.post("/api/v1/auth/register", json=sneaky).status_code == 422


def test_duplicate_email(client, email):
    register(client, email)
    assert register(client, email).status_code == 409


def test_login(client, email):
    register(client, email)
    assert login(client, email, "wrong-password-here").status_code == 401
    me = client.get("/api/v1/auth/me", headers=auth_header(client, email))
    assert me.json()["email"] == email


def test_only_admin_can_list_users(client, db, email):
    register(client, email)
    headers = auth_header(client, email)
    assert client.get("/api/v1/users", headers=headers).status_code == 403
    db.scalar(select(User).where(User.email == email)).role = Role.ADMIN
    db.commit()
    assert client.get("/api/v1/users", headers=headers).status_code == 200
