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

class Guide(BaseModel):
    concept: str
    what_happened: str
    how_to_fix: list[str]
    how_to_avoid: str
    example_bad: str | None = None
    example_good: str | None = None

class Issue(BaseModel):
    id: int
    file: str
    line: int
    column: int = 1
    severity: str        # Critical, High, Medium, Low
    category: str        # bug, security, performance, quality
    source: str          # javac or ruff
    confidence: str      # confirmed (compiler) or static (linter)
    code: str
    title: str
    explanation: str
    original_code: str
    suggestion: str
    corrected_code: str | None = None
    guide: Guide | None = None


class AnalysisSummary(BaseModel):
    total: int
    critical: int
    high: int
    medium: int
    low: int
    bugs: int
    security: int
    performance: int
    quality: int


class InputFile(BaseModel):
    path: str
    language: str
    content: str


class RawOutput(BaseModel):
    tool: str
    command: str
    stdout: str
    stderr: str


class AnalysisReport(BaseModel):
    review_id: int
    workspace_id: str
    files_analyzed: int
    skipped: list[str]
    tools_run: list[str]
    notes: list[str]
    summary: AnalysisSummary
    issues: list[Issue]
    inputs: list[InputFile] = Field(default_factory=list)
    raw_output: list[RawOutput] = Field(default_factory=list)


class AnalyzeRequest(BaseModel):
    title: str | None = Field(default=None, max_length=120)


class AccessDevice(BaseModel):
    client_ip: str
    device: str
    requests: int
    blocked: int
    last_seen: str


class AccessEntry(BaseModel):
    created_at: str
    client_ip: str
    device: str
    method: str
    path: str
    allowed: bool


class AccessSummary(BaseModel):
    allowed_ips: list[str]
    devices: list[AccessDevice]
    recent: list[AccessEntry]
    blocked: list[dict] = Field(default_factory=list)


class BlockRequest(BaseModel):
    client_ip: str = Field(min_length=1, max_length=64)
    device: str = Field(default="Unknown device", max_length=120)
    reason: str | None = Field(default=None, max_length=200)