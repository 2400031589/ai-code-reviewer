import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.services import auth


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "db_path", tmp_path / "test.db")
    monkeypatch.setattr(settings, "workspaces_dir", tmp_path / "workspaces")
    monkeypatch.setattr(settings, "require_login", True)
    monkeypatch.setattr(settings, "allowed_ips", ["*"])

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_password_hash_roundtrip():
    stored = auth.hash_password("correct horse battery")
    assert auth.verify_password("correct horse battery", stored)
    assert not auth.verify_password("wrong password", stored)


def test_data_is_locked_for_unapproved_device(client):
    assert client.get("/api/dashboard/stats").status_code == 403


def test_status_reports_setup_needed(client):
    body = client.get("/api/auth/status").json()
    assert body["needs_setup"] is True
    assert body["device_status"] == "pending"


def test_full_login_flow(client):
    auth.set_owner_password("correct horse battery")
    device_id = client.get("/api/auth/status").json()["device_id"]
    auth.set_device_status(device_id, "approved")

    assert client.get("/api/dashboard/stats").status_code == 401  # approved, but not logged in
    assert client.post("/api/auth/login", json={"password": "wrong"}).status_code == 401
    assert client.post("/api/auth/login", json={"password": "correct horse battery"}).status_code == 200
    assert client.get("/api/dashboard/stats").status_code == 200

    client.post("/api/auth/logout")
    assert client.get("/api/dashboard/stats").status_code == 401


def test_revoked_device_loses_access_immediately(client):
    auth.set_owner_password("correct horse battery")
    device_id = client.get("/api/auth/status").json()["device_id"]
    auth.set_device_status(device_id, "approved")
    client.post("/api/auth/login", json={"password": "correct horse battery"})
    assert client.get("/api/dashboard/stats").status_code == 200

    auth.set_device_status(device_id, "revoked")
    assert client.get("/api/dashboard/stats").status_code == 403