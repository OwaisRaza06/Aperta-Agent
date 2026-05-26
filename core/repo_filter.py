"""Filter repository file trees before sending context to the LLM."""

from __future__ import annotations

import fnmatch
from pathlib import PurePosixPath

LOCK_FILES = frozenset(
    {
        "package-lock.json",
        "yarn.lock",
        "poetry.lock",
    }
)

MEDIA_GLOBS = (
    "*.png",
    "*.jpg",
    "*.jpeg",
    "*.gif",
    "*.svg",
    "*.mp4",
    "*.mov",
    "*.exe",
    "*.dll",
    "*.bin",
)

HIDDEN_OR_ENV_NAMES = frozenset({".env", ".gitignore"})

SKIP_DIR_NAMES = frozenset(
    {
        ".git",
        ".vscode",
        "node_modules",
        "dist",
        "build",
        "__pycache__",
        "coverage",
    }
)


def _matches_any_glob(name: str, globs: tuple[str, ...]) -> bool:
    return any(fnmatch.fnmatch(name.lower(), g.lower()) for g in globs)


def should_exclude_path(path: str) -> bool:
    """Return True if a repository path should be dropped from context."""
    normalized = path.replace("\\", "/").strip("/")
    if not normalized:
        return False

    parts = normalized.split("/")
    name = parts[-1]

    if name in LOCK_FILES or name in HIDDEN_OR_ENV_NAMES:
        return True

    for part in parts:
        if part in SKIP_DIR_NAMES:
            return True
        if part.startswith(".") and part not in {".github"}:
            return True

    if _matches_any_glob(name, MEDIA_GLOBS):
        return True

    return False


def filter_paths(paths: list[str]) -> list[str]:
    """Keep only paths that pass filtering rules."""
    kept: list[str] = []
    for path in sorted(paths):
        if not should_exclude_path(path):
            kept.append(path)
    return kept


def build_structure_summary(paths: list[str], max_lines: int = 200) -> str:
    """Render a lightweight directory-style summary for the LLM."""
    filtered = filter_paths(paths)
    if not filtered:
        return "(no relevant files after filtering)"

    lines: list[str] = []
    for path in filtered[:max_lines]:
        depth = path.count("/")
        indent = "  " * depth
        name = PurePosixPath(path).name
        lines.append(f"{indent}{name}/" if path.endswith("/") else f"{indent}{name}")

    if len(filtered) > max_lines:
        lines.append(f"... ({len(filtered) - max_lines} more paths omitted)")
    return "\n".join(lines)
