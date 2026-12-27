import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from app.analyzers.common import read_source_lines
from app.analyzers.suggestions import suggest_for_javac
from app.schemas import Issue

# Example: src/App.java:12: error: ';' expected
DIAGNOSTIC = re.compile(r"^(?P<file>.+?\.java):(?P<line>\d+): (?P<kind>error|warning): (?P<msg>.+)$")
TIMEOUT_SECONDS = 60


def check_java(root: Path, rel_files: list[str], raw_log: list[dict]) -> tuple[list[Issue], str | None]:
    """Compile the Java files with javac. Returns (issues, note). Raw output is appended to raw_log."""
    if not rel_files:
        return [], None
    if shutil.which("javac") is None:
        return [], "javac was not found on PATH, so Java files were not checked."

    out_dir = tempfile.mkdtemp(prefix="javac-")
    try:
        proc = subprocess.run(
            ["javac", "-Xlint:all", "-sourcepath", ".", "-d", out_dir, *rel_files],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return [], "javac timed out."
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)

    raw_log.append({
        "tool": "javac",
        "command": "javac -Xlint:all -sourcepath . -d <temp folder> " + " ".join(rel_files),
        "stdout": proc.stdout or "",
        "stderr": proc.stderr or "",
    })

    output = (proc.stderr or "") + (proc.stdout or "")
    return _parse(output.splitlines(), root), None


def _parse(lines: list[str], root: Path) -> list[Issue]:
    issues: list[Issue] = []
    for text in lines:
        match = DIAGNOSTIC.match(text)
        if not match:
            continue

        file = match["file"].replace("\\", "/")
        line_no = int(match["line"])
        message = match["msg"].strip()
        is_error = match["kind"] == "error"

        source = read_source_lines(root, file)
        original = source[line_no - 1] if 0 < line_no <= len(source) else ""

        if is_error:
            suggestion, corrected = suggest_for_javac(message, original)
            explanation = (
                f"The Java compiler reported an error: {message}. "
                "The code cannot build until this is fixed."
            )
        else:
            suggestion = "Review this warning. It points to code that may work by accident or hide a bug."
            corrected = None
            explanation = f"The Java compiler reported a warning: {message}."

        issues.append(Issue(
            id=0,  # renumbered by the analysis service
            file=file,
            line=line_no,
            column=1,
            severity="Critical" if is_error else "Medium",
            category="bug" if is_error else "quality",
            source="javac",
            confidence="confirmed",
            code="javac",
            title=message,
            explanation=explanation,
            original_code=original.rstrip(),
            suggestion=suggestion,
            corrected_code=corrected,
        ))
    return issues