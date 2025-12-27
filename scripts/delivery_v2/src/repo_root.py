"""Repo root detection helper."""

from __future__ import annotations

from pathlib import Path


class RepoRootError(RuntimeError):
    """Raised when repo root can't be inferred."""


def find_repo_root(start: Path) -> Path:
    """
    Find repository root by walking up from `start` until required markers are found.

    This intentionally avoids relying on CWD so the CLI can be run from anywhere.
    """
    current = start.resolve()
    for _ in range(30):
        if (current / "mcp-tools-library").is_dir() and (current / "scripts").is_dir():
            return current
        if current.parent == current:
            break
        current = current.parent
    raise RepoRootError(
        f"Could not locate repo root starting from: {start}. "
        "Expected to find `mcp-tools-library/` and `scripts/`."
    )


