import pytest

from app.config import settings


@pytest.fixture(autouse=True)
def allow_test_client(monkeypatch):
    # FastAPI's TestClient reports its address as "testclient".
    monkeypatch.setattr(settings, "allowed_ips", ["testclient", "127.0.0.1", "::1"])
    # Older tests predate login. The auth tests switch it back on.
    monkeypatch.setattr(settings, "require_login", False)