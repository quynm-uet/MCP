"""Helpers for cleaning a git working tree in a target repo."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


class GitCleanError(RuntimeError):
    """Raised when git clean/restore fails."""


@dataclass(frozen=True)
class GitCommandResult:
    """Result of a git command."""

    argv: tuple[str, ...]
    returncode: int


def ensure_git_repo(repo_root: Path) -> None:
    if not (repo_root / ".git").exists():
        raise GitCleanError(
            f"Not a git repo (no .git found): {repo_root}. "
            "If this is a copied folder, set `target_repo_root` in delivery_v2_servers.yaml "
            "or pass `--target-repo-root` to point at the real git checkout."
        )


def _run_git(repo_root: Path, argv: list[str]) -> GitCommandResult:
    result = subprocess.run(argv, cwd=str(repo_root), check=False)
    return GitCommandResult(argv=tuple(argv), returncode=result.returncode)


def run_clean(repo_root: Path) -> None:
    """
    Run the requested cleanup sequence in `repo_root`:
    - git restore --staged .
    - git restore .
    - git clean -fd
    """
    ensure_git_repo(repo_root)

    steps = [
        ["git", "restore", "--staged", "."],
        ["git", "restore", "."],
        ["git", "clean", "-fd"],
    ]

    for argv in steps:
        r = _run_git(repo_root, argv)
        if r.returncode != 0:
            raise GitCleanError(
                f"Command failed with exit code {r.returncode}: {' '.join(r.argv)} (cwd={repo_root})"
            )


