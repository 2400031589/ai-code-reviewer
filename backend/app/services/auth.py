import hashlib
import hmac
import secrets
import time
from datetime import datetime, timedelta, timezone

from fastapi import Request

from app.config import settings
from app.db import get_connection
from app.services.access import device_label

DEVICE_COOKIE = "acr_device"
SESSION_COOKIE = "acr_session"
PBKDF2_ITERATIONS = 600_000
TRUSTED_PROXY_HOSTS = {"127.0.0.1", "::1"}

# Login throttling: after MAX_FAILURES wrong passwords from one device, block for WINDOW_SECONDS.
MAX_FAILURES = 5
WINDOW_SECONDS = 900
_failures: dict[str, list[float]] = {}


# ---------- password ----------

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, iterations, salt_hex, digest_hex = stored.split("$")
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
    )
    return hmac.compare_digest(digest.hex(), digest_hex)


def get_owner_hash() -> str | None:
    with get_connection() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = 'owner_password_hash'").fetchone()
    return row["value"] if row else None


def set_owner_password(password: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO settings (key, value) VALUES ('owner_password_hash', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (hash_password(password),),
        )


# ---------- login throttling ----------

def login_locked(key: str) -> bool:
    now = time.time()
    recent = [t for t in _failures.get(key, []) if now - t < WINDOW_SECONDS]
    _failures[key] = recent
    return len(recent) >= MAX_FAILURES


def record_failure(key: str) -> None:
    _failures.setdefault(key, []).append(time.time())


def clear_failures(key: str) -> None:
    _failures.pop(key, None)


# ---------- devices ----------

def is_trusted_local(request: Request) -> bool:
    """True when the request comes straight from this computer (not through a remote proxy)."""
    peer = request.client.host if request.client else ""
    if peer not in TRUSTED_PROXY_HOSTS:
        return False
    forwarded = request.headers.get("x-forwarded-for")
    if not forwarded:
        return True
    return forwarded.split(",")[0].strip() in TRUSTED_PROXY_HOSTS


def get_device(device_id: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM devices WHERE device_id = ?", (device_id,)).fetchone()
    return dict(row) if row else None


def get_or_create_device(device_id: str, ip: str, user_agent: str, auto_approve: bool) -> dict:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM devices WHERE device_id = ?", (device_id,)).fetchone()
        if row is None:
            status = "approved" if auto_approve else "pending"
            conn.execute(
                """
                INSERT INTO devices (device_id, status, label, client_ip, user_agent)
                VALUES (?, ?, ?, ?, ?)
                """,
                (device_id, status, device_label(user_agent), ip, user_agent),
            )
        else:
            conn.execute(
                "UPDATE devices SET last_seen = datetime('now', 'localtime'), client_ip = ? WHERE device_id = ?",
                (ip, device_id),
            )
    return get_device(device_id)


def set_device_status(device_id: str, status: str) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE devices SET status = ? WHERE device_id = ?", (status, device_id))
    if status == "revoked":
        with get_connection() as conn:
            conn.execute("DELETE FROM sessions WHERE device_id = ?", (device_id,))


def list_devices() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT device_id, status, label, client_ip, user_agent, first_seen, last_seen
            FROM devices
            ORDER BY CASE status WHEN 'pending' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END, last_seen DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]


# ---------- sessions ----------

def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(device_id: str) -> str:
    token = secrets.token_urlsafe(32)
    expires = _now() + timedelta(hours=settings.session_hours)
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO sessions (token_hash, device_id, expires_at) VALUES (?, ?, ?)",
            (_hash_token(token), device_id, expires.isoformat()),
        )
    return token


def session_valid(token: str | None, device_id: str) -> bool:
    if not token:
        return False
    with get_connection() as conn:
        row = conn.execute(
            "SELECT device_id, expires_at FROM sessions WHERE token_hash = ?",
            (_hash_token(token),),
        ).fetchone()
    if row is None or row["device_id"] != device_id:
        return False
    return row["expires_at"] > _now().isoformat()


def delete_session(token: str | None) -> None:
    if not token:
        return
    with get_connection() as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash_token(token),))