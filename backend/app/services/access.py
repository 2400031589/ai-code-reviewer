from fastapi import Request

from app.config import settings
from app.db import get_connection

# Only a request that comes from this computer may supply a forwarded address.
TRUSTED_PROXY_HOSTS = {"127.0.0.1", "::1"}


def client_ip(request: Request) -> str:
    peer = request.client.host if request.client else "unknown"
    forwarded = request.headers.get("x-forwarded-for")
    if peer in TRUSTED_PROXY_HOSTS and forwarded:
        return forwarded.split(",")[0].strip()
    return peer


def device_label(user_agent: str) -> str:
    """Turn a browser user-agent string into a readable 'OS · Browser' label."""
    ua = user_agent or ""

    if "Android" in ua:
        os_name = "Android"
    elif "iPhone" in ua or "iPad" in ua:
        os_name = "iOS"
    elif "Windows" in ua:
        os_name = "Windows"
    elif "Macintosh" in ua or "Mac OS X" in ua:
        os_name = "macOS"
    elif "Linux" in ua:
        os_name = "Linux"
    else:
        os_name = "Unknown OS"

    # Order matters: Edge and Chrome also contain "Safari/".
    if "Edg/" in ua:
        browser = "Edge"
    elif "OPR/" in ua:
        browser = "Opera"
    elif "Chrome/" in ua:
        browser = "Chrome"
    elif "Firefox/" in ua:
        browser = "Firefox"
    elif "Safari/" in ua:
        browser = "Safari"
    elif ua:
        browser = "Other browser"
    else:
        browser = "Unknown browser"

    return f"{os_name} · {browser}"


def is_allowed(ip: str) -> bool:
    # "*" lets any address connect. Device approval and login then protect the app.
    return "*" in settings.allowed_ips or ip in settings.allowed_ips

def is_blocked(ip: str) -> bool:
    with get_connection() as conn:
        row = conn.execute("SELECT 1 FROM blocked_devices WHERE client_ip = ?", (ip,)).fetchone()
    return row is not None


def block_device(ip: str, device: str, reason: str | None) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO blocked_devices (client_ip, device, reason)
            VALUES (?, ?, ?)
            ON CONFLICT(client_ip) DO UPDATE SET device = excluded.device, reason = excluded.reason
            """,
            (ip, device, reason),
        )


def unblock_device(ip: str) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM blocked_devices WHERE client_ip = ?", (ip,))


def list_blocked() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT client_ip, device, reason, blocked_at FROM blocked_devices ORDER BY blocked_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def log_access(ip: str, user_agent: str, method: str, path: str, allowed: bool) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO access_log (client_ip, device, user_agent, method, path, allowed)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (ip, device_label(user_agent), user_agent, method, path, int(allowed)),
        )


def summary(limit: int) -> dict:
    with get_connection() as conn:
        devices = conn.execute(
            """
            SELECT client_ip, device,
                   COUNT(*)            AS requests,
                   SUM(allowed = 0)    AS blocked,
                   MAX(created_at)     AS last_seen
            FROM access_log
            GROUP BY client_ip, device
            ORDER BY last_seen DESC
            """
        ).fetchall()
        recent = conn.execute(
            """
            SELECT created_at, client_ip, device, method, path, allowed
            FROM access_log
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return {
        "allowed_ips": settings.allowed_ips,
        "devices": [
            {**dict(row), "blocked": row["blocked"] or 0} for row in devices
        ],
        "recent": [
            {**dict(row), "allowed": bool(row["allowed"])} for row in recent
        ],
        "blocked": list_blocked(),
    }