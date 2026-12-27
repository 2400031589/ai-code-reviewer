import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from app.config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS reviews (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    title            TEXT    NOT NULL,
    source_type      TEXT    NOT NULL,
    files_analyzed   INTEGER NOT NULL DEFAULT 0,
    bugs_found       INTEGER NOT NULL DEFAULT 0,
    critical_issues  INTEGER NOT NULL DEFAULT 0,
    security_issues  INTEGER NOT NULL DEFAULT 0,
    tests_passed     INTEGER NOT NULL DEFAULT 0,
    created_at       TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS access_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    client_ip   TEXT    NOT NULL,
    device      TEXT    NOT NULL,
    user_agent  TEXT    NOT NULL,
    method      TEXT    NOT NULL,
    path        TEXT    NOT NULL,
    allowed     INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    client_ip     TEXT    NOT NULL,
    device        TEXT    NOT NULL,
    action        TEXT    NOT NULL,
    workspace_id  TEXT,
    path          TEXT,
    summary       TEXT    NOT NULL,
    detail        TEXT,
    before_text   TEXT,
    after_text    TEXT
);

CREATE TABLE IF NOT EXISTS blocked_devices (
    client_ip   TEXT PRIMARY KEY,
    device      TEXT NOT NULL,
    reason      TEXT,
    blocked_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS devices (
    device_id   TEXT PRIMARY KEY,
    status      TEXT NOT NULL DEFAULT 'pending',   -- pending, approved, revoked
    label       TEXT NOT NULL DEFAULT '',
    client_ip   TEXT NOT NULL DEFAULT '',
    user_agent  TEXT NOT NULL DEFAULT '',
    first_seen  TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    last_seen   TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash  TEXT PRIMARY KEY,
    device_id   TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    expires_at  TEXT NOT NULL
);
"""


def init_db() -> None:
    """Create the database file and tables if they do not exist."""
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(SCHEMA)


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a connection, commit on success, and always close it."""
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()