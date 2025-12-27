"""Helpers for running pre-commit in a target repo."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


class PreCommitError(RuntimeError):
    """Raised when pre-commit fails."""


def find_target_repo_root(start: Path) -> Path:
    """
    Walk up from `start` to find a repo root.

    Heuristics (first match wins):
    - `.git/` exists (git repo)
    - `.pre-commit-config.yaml` exists
    - `pyproject.toml` exists
    """
    current = start.resolve()
    if current.is_file():
        current = current.parent

    for _ in range(40):
        if (current / ".git").exists():
            return current
        if (current / ".pre-commit-config.yaml").is_file():
            return current
        if (current / "pyproject.toml").is_file():
            return current

        if current.parent == current:
            break
        current = current.parent

    raise PreCommitError(
        f"Could not infer target repo root starting from: {start}. "
        "Expected to find `.git/` or `.pre-commit-config.yaml` or `pyproject.toml`."
    )


def run_precommit(repo_root: Path) -> None:
    """Run `pre-commit run --all-files` in `repo_root`."""
    run_precommit_with_retries(repo_root, max_runs=2)


def run_precommit_with_retries(repo_root: Path, *, max_runs: int) -> None:
    """
    Run `pre-commit run --all-files` in `repo_root`, retrying if it auto-fixes.

    Many hooks return exit code 1 after applying fixes. In that case, a second run
    is often clean. We treat:
    - 0 as success
    - 1 as "hooks failed or fixed" (retryable up to `max_runs`)
    - 2+ as non-retryable error
    """
    if max_runs < 1:
        raise PreCommitError(f"Invalid max_runs={max_runs}. Must be >= 1.")
    if not (repo_root / ".git").exists():
        raise PreCommitError(
            f"Not a git repo (no .git found): {repo_root}. "
            "If this is a copied folder, set `target_repo_root` in delivery_v2_servers.yaml "
            "to point at the real git checkout."
        )

    cmd = [sys.executable, "-m", "pre_commit", "run", "--all-files"]
    last_code: int | None = None

    for attempt in range(1, max_runs + 1):
        result = subprocess.run(cmd, cwd=str(repo_root), check=False)
        last_code = result.returncode

        if last_code == 0:
            return

        # Exit code 1 is common when hooks auto-fix; retry.
        if last_code == 1 and attempt < max_runs:
            continue

        # Non-retryable, or out of retries.
        raise PreCommitError(
            f"pre-commit failed with exit code {last_code} in {repo_root} (attempt {attempt}/{max_runs})"
        )


