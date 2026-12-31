import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace as Row

from app.models import Role
from app.services.dora import calculate
from tests.test_incidents import header, sample

NOW = datetime(2026, 1, 10, tzinfo=UTC)
SINCE = NOW - timedelta(days=30)


def deployment(status, ago, sha, rework=False):
    at = NOW - timedelta(hours=ago)
    return Row(id=uuid.uuid4(), service="auth", status=status, deployed_at=at,
               commit_sha=sha, committed_at=at - timedelta(hours=2),
               changes=[], is_rework=rework)


def test_five_metrics():
    bad = deployment("failed", 10, "aaaaaaa")
    buggy = deployment("success", 8, "bbbbbbb")
    fix = deployment("success", 5, "ccccccc", rework=True)
    incident = Row(deployment_id=buggy.id, resolved_at=NOW - timedelta(hours=5))
    result = calculate([bad, buggy, fix], [incident], 30, SINCE)
    assert result["change_lead_time_hours"] == 2
    assert result["failed_deployment_recovery_hours"] == 2.5
    assert result["change_fail_rate"] == 0.667
    assert result["rework_rate"] == 0.333
    assert result["unrecovered_failures"] == 0


def test_no_data_is_not_zero():
    result = calculate([], [], 30, SINCE)
    assert result["change_lead_time_hours"] is None
    assert result["change_fail_rate"] is None


def test_unknown_deployment_is_rejected(client, db):
    headers = header(client, db, Role.ENGINEER)
    body = sample() | {"deployment_id": str(uuid.uuid4())}
    response = client.post("/api/v1/incidents", json=body, headers=headers)
    assert response.status_code == 422


def test_metrics_need_login(client):
    assert client.get("/api/v1/metrics/dora").status_code == 401
