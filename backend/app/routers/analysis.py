import hashlib
import json

from fastapi import APIRouter, Depends

from app.schemas import AnalysisReport, AnalyzeRequest
from app.services import analysis, audit
from app.services.actor import Actor, get_actor

router = APIRouter()


@router.post("/workspaces/{workspace_id}/analyze", response_model=AnalysisReport)
def analyze_workspace(
    workspace_id: str,
    actor: Actor = Depends(get_actor),
    body: AnalyzeRequest | None = None,
) -> AnalysisReport:
    report = analysis.run_analysis(workspace_id, body.title if body else None)

    # Keep the exact code that was analyzed, plus a hash of each file for later verification.
    snapshot = {f.path: f.content for f in report.inputs}
    file_hashes = {
        path: hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        for path, text in snapshot.items()
    }

    audit.record(
        actor,
        "analyze",
        f"Analyzed {report.files_analyzed} file(s): {report.summary.total} issue(s)",
        workspace_id=workspace_id,
        detail={
            "review_id": report.review_id,
            "tools": report.tools_run,
            "commands": [entry.command for entry in report.raw_output],
            "file_hashes": file_hashes,
            "issues": report.summary.total,
            "critical": report.summary.critical,
        },
        after=json.dumps(snapshot, ensure_ascii=False),
    )
    return report