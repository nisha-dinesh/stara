from datetime import UTC, datetime, timedelta

from app.models import Role
from tests.test_incidents import header

URL = "/api/v1/deployments"


def sample():
    now = datetime.now(UTC)
    return {"service": "auth", "environment": "production", "status": "success",
            "commit_sha": "abc1234",
            "committed_at": (now - timedelta(hours=2)).isoformat(),
            "deployed_at": (now - timedelta(hours=1)).isoformat()}


def test_engineer_can_record(client, db):
    headers = header(client, db, Role.ENGINEER)
    assert client.post(URL, json=sample(), headers=headers).status_code == 201
    assert client.get(URL, headers=headers).status_code == 200


def test_viewer_cannot_record(client, db):
    headers = header(client, db, Role.VIEWER)
    assert client.post(URL, json=sample(), headers=headers).status_code == 403


def test_rejects_bad_commit(client, db):
    headers = header(client, db, Role.ENGINEER)
    bad = sample() | {"commit_sha": "hello"}
    assert client.post(URL, json=bad, headers=headers).status_code == 422
