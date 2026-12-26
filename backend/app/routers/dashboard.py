from fastapi import APIRouter

from app.db import get_connection
from app.schemas import DashboardStats, RecentReview

router = APIRouter()


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats() -> DashboardStats:
    """Return dashboard numbers computed from the real review history.

    With no reviews yet, every number is zero. Nothing is hardcoded.
    """
    with get_connection() as conn:
        totals = conn.execute(
            """
            SELECT
                COALESCE(SUM(files_analyzed), 0)  AS total_files_analyzed,
                COALESCE(SUM(bugs_found), 0)      AS total_bugs_detected,
                COALESCE(SUM(critical_issues), 0) AS critical_issues,
                COALESCE(SUM(security_issues), 0) AS security_issues,
                COALESCE(SUM(tests_passed), 0)    AS successful_tests
            FROM reviews
            """
        ).fetchone()

        recent_rows = conn.execute(
            """
            SELECT id, title, source_type, bugs_found, created_at
            FROM reviews
            ORDER BY id DESC
            LIMIT 5
            """
        ).fetchall()

    return DashboardStats(
        **dict(totals),
        recent_reviews=[RecentReview(**dict(row)) for row in recent_rows],
    )