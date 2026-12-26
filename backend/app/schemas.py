from pydantic import BaseModel


class RecentReview(BaseModel):
    id: int
    title: str
    source_type: str
    bugs_found: int
    created_at: str


class DashboardStats(BaseModel):
    total_files_analyzed: int
    total_bugs_detected: int
    critical_issues: int
    security_issues: int
    successful_tests: int
    recent_reviews: list[RecentReview]


class HealthResponse(BaseModel):
    status: str
    app: str