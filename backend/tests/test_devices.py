import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.services import access as access_service


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "db_path", tmp_path / "test.db")
    monkeypatch.setattr(settings, "workspaces_dir", tmp_path / "workspaces")

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_blocked_device_gets_403(client, monkeypatch):
    # Keep the test client allowed while we set things up.
    monkeypatch.setattr(settings, "allowed_ips", ["testclient", "127.0.0.1", "::1"])
    assert client.get("/api/health").status_code == 200

    # Allowlisted addresses cannot be blocked from the dashboard.
    response = client.post("/api/devices/block", json={"client_ip": "testclient", "device": "Test device"})
    assert response.status_code == 400

    # Insert the blocklist row directly, then confirm the middleware refuses the device.
    access_service.block_device("testclient", "Test device", None)
    response = client.get("/api/dashboard/stats")
    assert response.status_code == 403
    assert "blocked" in response.json()["detail"]


def test_unblock_restores_access(client, monkeypatch):
    monkeypatch.setattr(settings, "allowed_ips", ["testclient", "127.0.0.1", "::1"])
    access_service.block_device("testclient", "Test device", None)
    assert client.get("/api/health").status_code == 403

    access_service.unblock_device("testclient")
    assert client.get("/api/health").status_code == 200