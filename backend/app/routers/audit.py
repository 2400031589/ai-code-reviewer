from fastapi import APIRouter, HTTPException, Query

from app.services import audit

router = APIRouter()


@router.get("/audit")
def list_audit(
    limit: int = Query(default=50, ge=1, le=500),
    workspace_id: str | None = None,
) -> list[dict]:
    return audit.list_events(limit, workspace_id)


@router.get("/audit/{event_id}")
def get_audit_event(event_id: int) -> dict:
    event = audit.get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Audit event not found")
    return event