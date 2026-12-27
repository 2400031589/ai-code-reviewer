import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.services.access import device_label


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "db_path", tmp_path / "test.db")
    monkeypatch.setattr(settings, "workspaces_dir", tmp_path / "workspaces")

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


WINDOWS_CHROME = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
ANDROID_CHROME = (
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36"
)


def test_device_label_is_readable():
    assert device_label(WINDOWS_CHROME) == "Windows · Chrome"
    assert device_label(ANDROID_CHROME) == "Android · Chrome"
    assert device_label("") == "Unknown OS · Unknown browser"


def test_request_is_logged_with_device(client):
    client.get("/api/dashboard/stats", headers={"User-Agent": WINDOWS_CHROME})

    body = client.get("/api/access").json()
    device = next(d for d in body["devices"] if d["device"] == "Windows · Chrome")
    assert device["client_ip"] == "testclient"
    assert device["requests"] >= 1
    assert body["recent"][0]["allowed"] is True


def test_unknown_ip_is_blocked_and_logged(client, monkeypatch):
    monkeypatch.setattr(settings, "allowed_ips", ["10.0.0.9"])
    response = client.get("/api/dashboard/stats", headers={"User-Agent": ANDROID_CHROME})
    assert response.status_code == 403

    # Restore access so the log can be read back.
    monkeypatch.setattr(settings, "allowed_ips", ["testclient", "127.0.0.1", "::1"])
    body = client.get("/api/access").json()
    blocked = next(e for e in body["recent"] if e["allowed"] is False)
    assert blocked["device"] == "Android · Chrome"
    assert blocked["path"] == "/api/dashboard/stats"