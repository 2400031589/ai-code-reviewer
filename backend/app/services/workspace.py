import io
import uuid
import zipfile
from pathlib import Path, PurePosixPath

from app.config import settings
from app.services.language import detect_language

MAX_FILE_BYTES = 1_000_000      # 1 MB per file
MAX_FILES = 500
MAX_TOTAL_BYTES = 50_000_000    # 50 MB total
IGNORED_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}


class WorkspaceError(Exception):
    """Raised for unsafe or invalid input. main.py turns it into an HTTP 400 response."""


def create_workspace() -> tuple[str, Path]:
    workspace_id = uuid.uuid4().hex
    root = settings.workspaces_dir / workspace_id
    root.mkdir(parents=True)
    return workspace_id, root


def get_root(workspace_id: str) -> Path:
    if not workspace_id.isalnum():
        raise WorkspaceError("Invalid workspace id")
    root = settings.workspaces_dir / workspace_id
    if not root.is_dir():
        raise WorkspaceError("Workspace not found")
    return root


def safe_relative_path(name: str) -> PurePosixPath:
    """Accept only plain relative paths. Reject absolute paths, '..' and drive letters."""
    rel = PurePosixPath(name.replace("\\", "/"))
    if (
        not rel.parts
        or rel.is_absolute()
        or any(part == ".." for part in rel.parts)
        or ":" in rel.parts[0]
    ):
        raise WorkspaceError(f"Unsafe path rejected: {name}")
    return rel


def resolve_inside(root: Path, rel: PurePosixPath) -> Path:
    """Final safety check: the resolved path must stay inside the workspace folder."""
    target = root.joinpath(*rel.parts).resolve()
    if not target.is_relative_to(root.resolve()):
        raise WorkspaceError(f"Unsafe path rejected: {rel}")
    return target


def zip_to_items(data: bytes) -> list[tuple[PurePosixPath, bytes]]:
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise WorkspaceError("File is not a valid ZIP archive") from exc

    with zf:
        infos = [info for info in zf.infolist() if not info.is_dir()]
        if sum(info.file_size for info in infos) > MAX_TOTAL_BYTES:
            raise WorkspaceError("ZIP is too large when extracted (limit 50 MB)")
        items = []
        for info in infos:
            rel = safe_relative_path(info.filename)  # blocks ../ entries
            items.append((rel, zf.read(info)))
    return items


def store_files(root: Path, items: list[tuple[PurePosixPath, bytes]]) -> tuple[int, list[str]]:
    """Write files into the workspace. Returns (saved_count, skipped_messages)."""
    saved = 0
    total = 0
    skipped: list[str] = []

    for rel, data in items:
        if any(part in IGNORED_DIRS for part in rel.parts):
            skipped.append(f"{rel} (ignored folder)")
            continue
        if len(data) > MAX_FILE_BYTES:
            skipped.append(f"{rel} (larger than 1 MB)")
            continue
        if b"\x00" in data[:8000]:
            skipped.append(f"{rel} (binary file)")
            continue

        saved += 1
        total += len(data)
        if saved > MAX_FILES or total > MAX_TOTAL_BYTES:
            raise WorkspaceError("Upload too large: limit is 500 files and 50 MB")

        target = resolve_inside(root, rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    return saved, skipped


def build_tree(root: Path, current: Path | None = None) -> list[dict]:
    """Return the folder structure as nested dicts for the frontend file tree."""
    current = current or root
    nodes: list[dict] = []
    # Folders first, then files, each sorted by name
    for entry in sorted(current.iterdir(), key=lambda p: (p.is_file(), p.name.lower())):
        rel = entry.relative_to(root).as_posix()
        if entry.is_dir():
            if entry.name in IGNORED_DIRS:
                continue
            nodes.append({
                "name": entry.name,
                "path": rel,
                "type": "dir",
                "language": None,
                "children": build_tree(root, entry),
            })
        else:
            nodes.append({
                "name": entry.name,
                "path": rel,
                "type": "file",
                "language": detect_language(entry.name),
                "children": [],
            })
    return nodes


def read_text(root: Path, rel: PurePosixPath) -> str:
    target = resolve_inside(root, rel)
    if not target.is_file():
        raise WorkspaceError("File not found")
    try:
        return target.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise WorkspaceError("File is not UTF-8 text") from exc


def write_text(root: Path, rel: PurePosixPath, content: str) -> None:
    target = resolve_inside(root, rel)
    if not target.is_file():
        raise WorkspaceError("File not found")
    target.write_text(content, encoding="utf-8")