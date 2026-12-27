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


def paste(client, filename: str, content: str) -> str:
    response = client.post("/api/workspaces/paste", json={"filename": filename, "content": content})
    assert response.status_code == 200
    return response.json()["workspace_id"]


def events_of(client, action: str) -> list[dict]:
    return [e for e in client.get("/api/audit").json() if e["action"] == action]


def test_paste_is_recorded_with_code(client):
    wid = paste(client, "a.py", "x = 1\n")

    paste_events = events_of(client, "paste")
    assert len(paste_events) == 1
    assert paste_events[0]["workspace_id"] == wid
    assert paste_events[0]["client_ip"] == "testclient"

    detail = client.get(f"/api/audit/{paste_events[0]['id']}").json()
    assert detail["after_text"] == "x = 1\n"


def test_save_records_before_after_and_diff(client):
    wid = paste(client, "a.py", "x = 1\n")
    client.put(f"/api/workspaces/{wid}/file", json={"path": "a.py", "content": "x = 2\n"})

    save = events_of(client, "save")[0]
    detail = client.get(f"/api/audit/{save['id']}").json()
    assert detail["before_text"] == "x = 1\n"
    assert detail["after_text"] == "x = 2\n"
    assert "-x = 1" in detail["diff"]
    assert "+x = 2" in detail["diff"]


def test_unchanged_save_is_not_recorded(client):
    wid = paste(client, "a.py", "x = 1\n")
    client.put(f"/api/workspaces/{wid}/file", json={"path": "a.py", "content": "x = 1\n"})
    assert events_of(client, "save") == []


def test_analyze_records_commands_and_code_snapshot(client):
    wid = paste(client, "a.py", "import os\n")
    client.post(f"/api/workspaces/{wid}/analyze", json={})

    analyze = events_of(client, "analyze")[0]
    detail = client.get(f"/api/audit/{analyze['id']}").json()
    assert detail["snapshot"]["a.py"] == "import os\n"
    assert any("ruff" in command for command in detail["detail"]["commands"])
    assert detail["detail"]["file_hashes"]["a.py"]


def test_missing_event_returns_404(client):
    response = client.get("/api/audit/99999")
    assert response.status_code == 404