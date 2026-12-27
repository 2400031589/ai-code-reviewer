import shutil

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


def analyze(client, workspace_id: str) -> dict:
    response = client.post(f"/api/workspaces/{workspace_id}/analyze", json={})
    assert response.status_code == 200
    return response.json()


def test_python_unused_import_is_reported(client):
    wid = paste(client, "a.py", "import os\n\nx = 1\n")
    report = analyze(client, wid)

    issue = next(i for i in report["issues"] if i["code"] == "F401")
    assert issue["file"] == "a.py"
    assert issue["line"] == 1
    assert issue["confidence"] == "static"
    assert issue["suggestion"]


@pytest.mark.skipif(shutil.which("javac") is None, reason="javac is not installed")
def test_java_missing_semicolon_is_confirmed_with_fix(client):
    code = (
        "public class Broken {\n"
        "    public static int add(int a, int b) {\n"
        "        return a + b\n"
        "    }\n"
        "}\n"
    )
    wid = paste(client, "Broken.java", code)
    report = analyze(client, wid)

    issue = next(i for i in report["issues"] if i["source"] == "javac" and i["line"] == 3)
    assert issue["severity"] == "Critical"
    assert issue["confidence"] == "confirmed"
    assert issue["corrected_code"].rstrip().endswith("b;")


def test_analysis_updates_dashboard(client):
    wid = paste(client, "a.py", "import os\n")
    analyze(client, wid)

    stats = client.get("/api/dashboard/stats").json()
    assert stats["total_bugs_detected"] >= 1
    assert len(stats["recent_reviews"]) == 1


def test_unknown_workspace_is_rejected(client):
    response = client.post("/api/workspaces/abc123/analyze", json={})
    assert response.status_code == 400