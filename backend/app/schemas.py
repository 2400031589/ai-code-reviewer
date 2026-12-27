from pydantic import BaseModel, Field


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


class TreeNode(BaseModel):
    name: str
    path: str
    type: str  # "file" or "dir"
    language: str | None = None
    children: list["TreeNode"] = []


class WorkspaceCreated(BaseModel):
    workspace_id: str
    files_saved: int
    skipped: list[str]
    tree: list[TreeNode]


class PasteRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content: str = Field(max_length=2_000_000)


class FileContent(BaseModel):
    path: str
    language: str
    content: str


class FileSave(BaseModel):
    path: str = Field(min_length=1, max_length=1024)
    content: str = Field(max_length=2_000_000)