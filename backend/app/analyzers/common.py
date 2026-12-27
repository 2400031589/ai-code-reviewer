from pathlib import Path


def read_source_lines(root: Path, rel: str) -> list[str]:
    """Return the lines of a workspace file, or an empty list if it cannot be read."""
    try:
        return (root / rel).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []