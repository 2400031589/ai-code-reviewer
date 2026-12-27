import pytest
from fastapi.testclient import TestClient

from app.config import settings


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "db_path", tmp_path / "test.db")
    monkeypatch.setattr(settings, "workspaces_dir", tmp_path / "workspaces")

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_blocked_device_gets_403(client, monkeypatch):
    # Allow the test client, then block it.
    monkeypatch.setattr(settings, "allowed_ips", ["testclient", "127.0.0.1", "::1", "10.0.0.5"])
    assert client.get("/api/health").status_code == 200

    response = client.post("/api/devices/block", json={"client_ip": "testclient", "device": "Test device"})
    assert response.status_code == 400  # allowlisted addresses cannot be blocked

    monkeypatch.setattr(settings, "allowed_ips", ["127.0.0.1", "::1"])
    response = client.post("/api/devices/block", json={"client_ip": "testclient", "device": "Test device"})
    assert response.status_code == 200

    blocked = client.get("/api/dashboard/stats")
    assert blocked.status_code == 403
    assert "blocked" in blocked.json()["detail"]

from app.services import access as access_service


def test_unblock_restores_access(client, monkeypatch):
    monkeypatch.setattr(settings, "allowed_ips", ["testclient", "127.0.0.1", "::1"])
    access_service.block_device("testclient", "Test device", None)
    assert client.get("/api/health").status_code == 403

    access_service.unblock_device("testclient")
    assert client.get("/api/health").status_code == 200