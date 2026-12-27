import json
import subprocess
import sys
from pathlib import Path

from app.analyzers.common import read_source_lines
from app.analyzers.suggestions import (
    category_for_ruff,
    severity_for_ruff,
    suggest_for_ruff,
)
from app.schemas import Issue

# E9: syntax errors, F: pyflakes bugs, B: bugbear, S: security,
# SIM/RET: simplifications, PERF: performance
RULES = "E9,F,B,S,SIM,RET,PERF"
TIMEOUT_SECONDS = 60


def check_python(root: Path, rel_files: list[str], raw_log: list[dict]) -> tuple[list[Issue], str | None]:
    """Run Ruff on the Python files. Returns (issues, note). Raw output is appended to raw_log."""
    if not rel_files:
        return [], None

    args = [
        "ruff", "check",
        "--isolated", "--no-cache", "--exit-zero",
        "--output-format", "json", "--select", RULES,
        *rel_files,
    ]
    try:
        proc = subprocess.run(
            [sys.executable, "-m", *args],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TIMEOUT_SECONDS,
        )
    except (subprocess.TimeoutExpired, OSError):
        return [], "Ruff could not run, so Python files were not checked."

    raw_log.append({
        "tool": "ruff",
        "command": "python -m " + " ".join(args),
        "stdout": proc.stdout or "",
        "stderr": proc.stderr or "",
    })

    if not proc.stdout.strip():
        detail = proc.stderr.strip()[:200] or "Is ruff installed in the backend venv?"
        return [], f"Ruff produced no output: {detail}"

    try:
        entries = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return [], "Ruff output could not be read."

    root_resolved = root.resolve()
    issues: list[Issue] = []
    for entry in entries:
        try:
            rel = Path(entry["filename"]).resolve().relative_to(root_resolved).as_posix()
        except ValueError:
            continue

        code = entry.get("code") or "RUFF"
        message = entry.get("message", "")
        row = entry["location"]["row"]
        column = entry["location"]["column"]

        source = read_source_lines(root, rel)
        original = source[row - 1] if 0 < row <= len(source) else ""

        fix = entry.get("fix") or None
        fix_message = fix.get("message") if fix else None
        corrected = _apply_fix_to_line(original, fix, row) if fix else None

        issues.append(Issue(
            id=0,
            file=rel,
            line=row,
            column=column,
            severity=severity_for_ruff(code),
            category=category_for_ruff(code),
            source="ruff",
            confidence="static",
            code=code,
            title=message,
            explanation=(
                f"Ruff rule {code} flagged this: {message}. "
                "This is a static check, so confirm the problem in context before changing the code."
            ),
            original_code=original.rstrip(),
            suggestion=suggest_for_ruff(code, message, fix_message),
            corrected_code=corrected,
        ))
    return issues, None


def _apply_fix_to_line(line: str, fix: dict, row: int) -> str | None:
    """Apply Ruff's edits to one line. Returns None if an edit spans lines or touches another line."""
    edits = fix.get("edits") or []
    if not edits:
        return None
    for edit in edits:
        if edit["location"]["row"] != row or edit["end_location"]["row"] != row:
            return None

    text = line
    for edit in sorted(edits, key=lambda e: e["location"]["column"], reverse=True):
        start = edit["location"]["column"] - 1
        end = edit["end_location"]["column"] - 1
        text = text[:start] + edit["content"] + text[end:]
    return text