from pathlib import PurePosixPath

# Extension → language name. Monaco uses the same names for highlighting.
EXTENSION_LANGUAGES = {
    ".py": "python",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".java": "java",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".sql": "sql",
}


def detect_language(filename: str) -> str:
    """Return the language for a file name, or 'plaintext' if it is not supported."""
    return EXTENSION_LANGUAGES.get(PurePosixPath(filename).suffix.lower(), "plaintext")