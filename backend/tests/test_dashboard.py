import pytest
from fastapi.testclient import TestClient

from app import db
from app.config import settings


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Point the app at a temporary database for each test.
    monkeypatch.setattr(settings, "db_path", tmp_path / "test.db")

    from app.main import app

    with TestClient(app) as test_client:  # triggers lifespan -> init_db()
        yield test_client


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_stats_are_zero_when_no_reviews(client):
    data = client.get("/api/dashboard/stats").json()
    assert data["total_files_analyzed"] == 0
    assert data["total_bugs_detected"] == 0
    assert data["recent_reviews"] == []


def test_stats_sum_real_rows(client):
    with db.get_connection() as conn:
        conn.execute(
            """INSERT INTO reviews
               (title, source_type, files_analyzed, bugs_found,
                critical_issues, security_issues, tests_passed)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("First review", "paste", 3, 5, 1, 2, 4),
        )
        conn.execute(
            """INSERT INTO reviews
               (title, source_type, files_analyzed, bugs_found,
                critical_issues, security_issues, tests_passed)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("Second review", "folder", 10, 7, 0, 1, 6),
        )

    data = client.get("/api/dashboard/stats").json()
    assert data["total_files_analyzed"] == 13
    assert data["total_bugs_detected"] == 12
    assert data["critical_issues"] == 1
    assert data["security_issues"] == 3
    assert data["successful_tests"] == 10
    # Newest review first
    assert data["recent_reviews"][0]["title"] == "Second review"