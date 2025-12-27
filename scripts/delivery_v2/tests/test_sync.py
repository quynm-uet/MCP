"""Tests for delivery_v2 sync behavior."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.config import ServerSpec
from src.sync import execute_sync, plan_sync
from src.precommit import find_target_repo_root
from src.precommit import run_precommit_with_retries
from src.git_clean import run_clean
from src.strip_imports import rewrite_destination_python_files, strip_mcp_core_import_lines


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_execute_sync_replaces_destination(tmp_path: Path) -> None:
    src = tmp_path / "src_toolset"
    dst = tmp_path / "dst_toolset"

    _write_file(src / "a.txt", "A1")
    _write_file(src / "nested" / "b.txt", "B1")

    # Pre-existing destination with different content that must be replaced.
    _write_file(dst / "old.txt", "OLD")
    _write_file(dst / "nested" / "b.txt", "B_OLD")

    spec = ServerSpec(name="internal_retail", source=src, destination=dst)
    plan = plan_sync(spec)

    execute_sync(plan, dry_run=False)

    assert (dst / "a.txt").read_text(encoding="utf-8") == "A1"
    assert (dst / "nested" / "b.txt").read_text(encoding="utf-8") == "B1"
    assert not (dst / "old.txt").exists()


def test_execute_sync_dry_run_makes_no_changes(tmp_path: Path) -> None:
    src = tmp_path / "src_toolset"
    dst = tmp_path / "dst_toolset"

    _write_file(src / "a.txt", "A1")
    _write_file(dst / "old.txt", "OLD")

    spec = ServerSpec(name="internal_retail", source=src, destination=dst)
    plan = plan_sync(spec)

    execute_sync(plan, dry_run=True)

    assert (dst / "old.txt").exists()
    assert not (dst / "a.txt").exists()


def test_find_target_repo_root_prefers_git(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    dest = repo / "ms_toloka_servers" / "ms_toloka_servers" / "toolslib" / "internal_retail"
    dest.mkdir(parents=True)

    assert find_target_repo_root(dest) == repo


def test_run_precommit_with_retries_retries_on_exit_1(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir(parents=True)
    (repo / ".git").mkdir(parents=True)

    codes = [1, 0]

    class _Result:
        def __init__(self, returncode: int) -> None:
            self.returncode = returncode

    def _fake_run(*args: object, **kwargs: object) -> _Result:
        return _Result(codes.pop(0))

    monkeypatch.setattr("src.precommit.subprocess.run", _fake_run)

    run_precommit_with_retries(repo, max_runs=2)


def test_run_clean_runs_expected_git_commands(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)

    seen: list[tuple[str, ...]] = []

    class _Result:
        def __init__(self, returncode: int) -> None:
            self.returncode = returncode

    def _fake_run(argv: list[str], cwd: str, check: bool) -> _Result:  # type: ignore[no-untyped-def]
        assert check is False
        assert cwd == str(repo)
        seen.append(tuple(argv))
        return _Result(0)

    monkeypatch.setattr("src.git_clean.subprocess.run", _fake_run)

    run_clean(repo)

    assert seen == [
        ("git", "restore", "--staged", "."),
        ("git", "restore", "."),
        ("git", "clean", "-fd"),
    ]


def test_load_config_supports_target_repo_root(tmp_path: Path) -> None:
    from src.config import load_config

    repo_root = tmp_path / "repo"
    repo_root.mkdir(parents=True)

    cfg_path = repo_root / "delivery_v2_servers.yaml"
    cfg_path.write_text(
        "\n".join(
            [
                "target_repo_root: some/default_repo",
                "servers:",
                "  - name: internal_retail",
                "    source: mcp-tools-library/src/mcp_tools_library/internal_retail",
                "    destination: some/dst",
                "    target_repo_root: some/real_repo",
                "",
            ]
        ),
        encoding="utf-8",
    )

    cfg = load_config(cfg_path, repo_root=repo_root)
    assert cfg.servers[0].target_repo_root == (repo_root / "some/real_repo").resolve()
    assert cfg.target_repo_root == (repo_root / "some/default_repo").resolve()


def test_strip_mcp_core_import_lines(tmp_path: Path) -> None:
    root = tmp_path / "dst"
    root.mkdir(parents=True)

    p1 = root / "a.py"
    p1.write_text(
        "\n".join(
            [
                "from mcp_core import Tool",
                "from mcp_core.db.database import InMemoryDatabase",
                "from pathlib import Path",
                "",
                "def x():",
                "    return 1",
                "",
            ]
        ),
        encoding="utf-8",
    )

    p2 = root / "nested" / "b.py"
    p2.parent.mkdir(parents=True, exist_ok=True)
    p2.write_text(
        "\n".join(
            [
                "  from mcp_core import create_mcp_app",
                "print('ok')",
                "",
            ]
        ),
        encoding="utf-8",
    )

    res = strip_mcp_core_import_lines(root)
    assert res.files_scanned == 2
    assert res.files_modified == 2
    assert res.lines_removed == 3

    assert "from mcp_core import" not in p1.read_text(encoding="utf-8")
    assert "from mcp_core.db" not in p1.read_text(encoding="utf-8")
    assert "from mcp_core import" not in p2.read_text(encoding="utf-8")


def test_rewrite_destination_python_files_rewrites_and_injects(tmp_path: Path) -> None:
    root = tmp_path / "dst"
    tools_dir = root / "tools"
    tools_dir.mkdir(parents=True)

    tool_file = tools_dir / "my_tool.py"
    tool_file.write_text(
        "\n".join(
            [
                '"""Module."""',
                "from __future__ import annotations",
                "",
                "from mcp_core import Tool",
                "from mcp_core.db.database import InMemoryDatabase",
                "from mcp_tools_library.internal_retail.azure.models import User",
                "",
                "class MyTool(Tool):",
                "    pass",
                "",
            ]
        ),
        encoding="utf-8",
    )

    res = rewrite_destination_python_files(root)
    assert res.files_scanned == 1
    assert res.files_modified == 1
    assert res.mcp_core_import_lines_removed == 2
    assert res.mcp_tools_library_from_rewritten == 1
    assert res.toloka_tool_import_injected == 2

    updated = tool_file.read_text(encoding="utf-8")
    assert "from mcp_core import Tool" not in updated
    assert "from mcp_core.db" not in updated
    assert (
        "from ms_toloka_servers.toolslib.internal_retail.azure.models import User" in updated
    )
    assert (
        "from ms_toloka_servers.utils.sandbox_tools_system import InMemoryDatabase, Tool, "
        "get_schema_without_refs, get_typesense"
        in updated
    )
    assert (
        "from ms_toloka_servers.utils.typesense_helpers import TypesenseIndex"
        in updated
    )
