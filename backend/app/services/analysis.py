from collections import Counter
from pathlib import Path

from app.analyzers import java_javac, python_ruff
from app.db import get_connection
from app.schemas import AnalysisReport, AnalysisSummary, InputFile, Issue, RawOutput
from app.services import workspace
from app.services.guidance import guide_for
from app.services.language import detect_language

# Limit how much of each file is sent back to the browser.
MAX_INPUT_CHARS = 200_000


def run_analysis(workspace_id: str, title: str | None) -> AnalysisReport:
    root = workspace.get_root(workspace_id)
    all_files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    python_files = [f for f in all_files if f.lower().endswith(".py")]
    java_files = [f for f in all_files if f.lower().endswith(".java")]
    analyzed = python_files + java_files
    skipped = [f for f in all_files if f not in analyzed]

    notes: list[str] = []
    tools: list[str] = []
    issues: list[Issue] = []
    raw_log: list[dict] = []

    if python_files:
        tools.append("ruff")
        found, note = python_ruff.check_python(root, python_files, raw_log)
        issues.extend(found)
        if note:
            notes.append(note)

    if java_files:
        tools.append("javac -Xlint:all")
        found, note = java_javac.check_java(root, java_files, raw_log)
        issues.extend(found)
        if note:
            notes.append(note)

    if not all_files:
        notes.append("The workspace is empty.")
    elif not analyzed:
        notes.append("No Python or Java files to check yet. Supported today: .py and .java.")

    inputs = [
        InputFile(
            path=f,
            language=detect_language(f),
            content=_read_input(root, f),
        )
        for f in analyzed
    ]

    numbered = [
        issue.model_copy(
            update={
                "id": n,
                "guide": guide_for(issue.source, issue.code, issue.title, issue.original_code, issue.line),
            }
        )
        for n, issue in enumerate(issues, start=1)
    ]

    summary = _summarize(numbered)
    review_id = _save_review(
        title or f"Analysis of workspace {workspace_id[:8]}",
        len(analyzed),
        summary,
    )

    return AnalysisReport(
        review_id=review_id,
        workspace_id=workspace_id,
        files_analyzed=len(analyzed),
        skipped=skipped,
        tools_run=tools,
        notes=notes,
        summary=summary,
        issues=numbered,
        inputs=inputs,
        raw_output=[RawOutput(**entry) for entry in raw_log],
    )


def _read_input(root: Path, rel: str) -> str:
    text = (root / rel).read_text(encoding="utf-8", errors="replace")
    return text[:MAX_INPUT_CHARS]


def _summarize(issues: list[Issue]) -> AnalysisSummary:
    severity = Counter(i.severity for i in issues)
    category = Counter(i.category for i in issues)
    return AnalysisSummary(
        total=len(issues),
        critical=severity["Critical"],
        high=severity["High"],
        medium=severity["Medium"],
        low=severity["Low"],
        bugs=category["bug"],
        security=category["security"],
        performance=category["performance"],
        quality=category["quality"],
    )


def _save_review(title: str, files_analyzed: int, summary: AnalysisSummary) -> int:
    """Store the review so the dashboard and history can show it."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO reviews
                (title, source_type, files_analyzed, bugs_found,
                 critical_issues, security_issues, tests_passed)
            VALUES (?, 'workspace', ?, ?, ?, ?, 0)
            """,
            (title, files_analyzed, summary.total, summary.critical, summary.security),
        )
        return cursor.lastrowid