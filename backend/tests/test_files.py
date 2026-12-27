import io
import zipfile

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


def make_zip(entries: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, data in entries.items():
            zf.writestr(name, data)
    return buffer.getvalue()


def paste(client, filename: str, content: str) -> dict:
    response = client.post("/api/workspaces/paste", json={"filename": filename, "content": content})
    assert response.status_code == 200
    return response.json()


def test_paste_creates_workspace_and_tree(client):
    body = paste(client, "main.py", "print('hi')\n")
    assert body["files_saved"] == 1
    assert body["tree"][0]["name"] == "main.py"
    assert body["tree"][0]["language"] == "python"


def test_zip_upload_extracts_files(client):
    data = make_zip({"proj/app.py": b"x = 1\n", "proj/lib/util.c": b"int a;\n"})
    response = client.post("/api/workspaces/zip", files={"file": ("p.zip", data, "application/zip")})
    assert response.status_code == 200
    assert response.json()["files_saved"] == 2


def test_zip_path_traversal_is_rejected(client):
    data = make_zip({"../evil.txt": b"bad"})
    response = client.post("/api/workspaces/zip", files={"file": ("p.zip", data, "application/zip")})
    assert response.status_code == 400
    assert "Unsafe path" in response.json()["detail"]


def test_binary_and_ignored_files_are_skipped(client):
    files = [
        ("files", ("node_modules/x.js", b"a", "text/plain")),
        ("files", ("img.bin", b"\x00\x01\x02", "application/octet-stream")),
        ("files", ("ok.py", b"x = 1", "text/plain")),
    ]
    body = client.post("/api/workspaces/upload", files=files).json()
    assert body["files_saved"] == 1
    assert len(body["skipped"]) == 2


def test_save_file_roundtrip(client):
    wid = paste(client, "a.sql", "SELECT 1;")["workspace_id"]

    saved = client.put(f"/api/workspaces/{wid}/file", json={"path": "a.sql", "content": "SELECT 2;"})
    assert saved.status_code == 200

    loaded = client.get(f"/api/workspaces/{wid}/file", params={"path": "a.sql"}).json()
    assert loaded["content"] == "SELECT 2;"
    assert loaded["language"] == "sql"


def test_unsafe_path_rejected_on_read(client):
    wid = paste(client, "a.py", "x = 1")["workspace_id"]
    response = client.get(f"/api/workspaces/{wid}/file", params={"path": "../../etc/passwd"})
    assert response.status_code == 400