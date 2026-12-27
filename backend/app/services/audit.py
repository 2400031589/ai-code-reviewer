import difflib
import json

from app.db import get_connection
from app.services.actor import Actor

# Stored text is capped so one large file cannot fill the database.
MAX_STORED_CHARS = 200_000


def _cap(text: str | None) -> str | None:
    return None if text is None else text[:MAX_STORED_CHARS]


def record(
    actor: Actor,
    action: str,
    summary: str,
    workspace_id: str | None = None,
    path: str | None = None,
    detail: dict | None = None,
    before: str | None = None,
    after: str | None = None,
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO audit_log
                (client_ip, device, action, workspace_id, path, summary, detail, before_text, after_text)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                actor.ip,
                actor.device,
                action,
                workspace_id,
                path,
                summary,
                json.dumps(detail or {}, ensure_ascii=False)[:MAX_STORED_CHARS],
                _cap(before),
                _cap(after),
            ),
        )


def list_events(limit: int, workspace_id: str | None = None) -> list[dict]:
    sql = """
        SELECT id, created_at, client_ip, device, action, workspace_id, path, summary
        FROM audit_log
    """
    params: list = []
    if workspace_id:
        sql += " WHERE workspace_id = ?"
        params.append(workspace_id)
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def get_event(event_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM audit_log WHERE id = ?", (event_id,)).fetchone()
    if row is None:
        return None

    event = dict(row)
    event["detail"] = _load_json(event["detail"], default={})

    snapshot = None
    diff = ""
    if event["action"] == "analyze":
        # For analysis, after_text holds the exact code that was analyzed.
        snapshot = _load_json(event["after_text"], default=None)
    else:
        diff = make_diff(event["before_text"], event["after_text"], event["path"] or "file")

    event["snapshot"] = snapshot
    event["diff"] = diff
    return event


def make_diff(before: str | None, after: str | None, name: str) -> str:
    if before is None and after is None:
        return ""
    return "".join(
        difflib.unified_diff(
            (before or "").splitlines(keepends=True),
            (after or "").splitlines(keepends=True),
            fromfile=f"{name} (before)",
            tofile=f"{name} (after)",
        )
    )


def _load_json(text: str | None, default):
    if not text:
        return default
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # The stored text was cut at the size limit.
        return default