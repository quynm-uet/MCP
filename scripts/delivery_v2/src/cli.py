"""CLI interface using typer."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Optional

import typer

from .config import ConfigError, DeliveryConfig, load_config
from .git_clean import GitCleanError, run_clean
from .precommit import PreCommitError, find_target_repo_root, run_precommit_with_retries
from .repo_root import RepoRootError, find_repo_root
from .sync import SyncError, execute_sync, plan_sync
from .strip_imports import StripError, rewrite_destination_python_files


app = typer.Typer(
    name="delivery-v2",
    help="Sync selected toolsets from mcp-tools-library into a target toolslib folder.",
    add_completion=False,
)

_DEFAULT_CONFIG_PATH = Path("scripts/delivery_v2/delivery_v2_servers.yaml")


def _load(config_path: Path) -> tuple[Path, DeliveryConfig]:
    repo_root = find_repo_root(Path(__file__).resolve())
    config = load_config((repo_root / config_path).resolve(), repo_root=repo_root)
    return repo_root, config


@app.callback()
def _callback() -> None:
    """Sync toolsets into a target toolslib folder."""


@app.command("list")
def list_servers(
    config: Annotated[
        Path,
        typer.Option(
            "--config",
            "-c",
            help="Path to YAML config, relative to repo root.",
        ),
    ] = _DEFAULT_CONFIG_PATH,
) -> None:
    """List servers available in the config."""
    try:
        _, cfg = _load(config)
    except (RepoRootError, ConfigError) as e:
        typer.secho(f"Config error: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2) from e

    for spec in cfg.servers:
        typer.echo(spec.name)


@app.command()
def clean(
    config: Annotated[
        Path,
        typer.Option(
            "--config",
            "-c",
            help="Path to YAML config, relative to repo root.",
        ),
    ] = _DEFAULT_CONFIG_PATH,
    server: Annotated[
        Optional[str],
        typer.Option(
            "--server",
            help="If provided, only clean the matching server name from config.",
        ),
    ] = None,
    target_repo_root: Annotated[
        Optional[Path],
        typer.Option(
            "--target-repo-root",
            help=(
                "Override target repo root (where to run git clean/restore). "
                "If omitted, inferred from destination or read from config."
            ),
        ),
    ] = None,
) -> None:
    """
    Clean target repo working trees (destructive).

    Runs, in each inferred target repo:
    - git restore --staged .
    - git restore .
    - git clean -fd
    """
    try:
        repo_root, cfg = _load(config)
    except (RepoRootError, ConfigError) as e:
        typer.secho(f"Config error: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2) from e

    specs = list(cfg.servers)
    if server is not None:
        specs = [s for s in specs if s.name == server]
        if not specs:
            typer.secho(
                f"Server not found in config: {server}", fg=typer.colors.RED, err=True
            )
            raise typer.Exit(code=2)

    typer.echo(f"Repo root: {repo_root}")
    typer.echo(f"Config:    {config}")
    typer.echo()

    target_repo_roots: set[Path] = set()
    if target_repo_root is not None:
        target_repo_roots.add(target_repo_root.resolve())
    elif cfg.target_repo_root is not None:
        target_repo_roots.add(cfg.target_repo_root)
    else:
        for spec in specs:
            try:
                if spec.target_repo_root is not None:
                    target_repo_roots.add(spec.target_repo_root)
                else:
                    target_repo_roots.add(find_target_repo_root(spec.destination))
            except PreCommitError as e:
                typer.secho(
                    f"Target repo detection error: {e}", fg=typer.colors.RED, err=True
                )
                raise typer.Exit(code=2) from e

    for target_root in sorted(target_repo_roots):
        typer.secho(f"Cleaning: {target_root}", fg=typer.colors.MAGENTA)
        try:
            run_clean(target_root)
            typer.secho("Cleaned.", fg=typer.colors.GREEN)
        except GitCleanError as e:
            typer.secho(f"Clean failed: {e}", fg=typer.colors.RED, err=True)
            raise typer.Exit(code=1) from e


@app.command()
def sync(
    config: Annotated[
        Path,
        typer.Option(
            "--config",
            "-c",
            help="Path to YAML config, relative to repo root.",
        ),
    ] = _DEFAULT_CONFIG_PATH,
    server: Annotated[
        Optional[str],
        typer.Option(
            "--server",
            help="If provided, only sync the matching server name from config.",
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="Print what would happen without modifying the filesystem.",
        ),
    ] = False,
    no_pre_commit: Annotated[
        bool,
        typer.Option(
            "--no-pre-commit",
            help="Do not run `pre-commit run --all-files` in the target repo(s).",
        ),
    ] = False,
    pre_commit_max_runs: Annotated[
        int,
        typer.Option(
            "--pre-commit-max-runs",
            min=1,
            help="How many times to run pre-commit per target repo (helps when hooks auto-fix on first run).",
        ),
    ] = 2,
    target_repo_root: Annotated[
        Optional[Path],
        typer.Option(
            "--target-repo-root",
            help=(
                "Override target repo root (where to run pre-commit). "
                "If omitted, inferred from destination or read from config."
            ),
        ),
    ] = None,
    no_strip_mcp_core_imports: Annotated[
        bool,
        typer.Option(
            "--no-strip-mcp-core-imports",
            help="Do not run destination Python rewrite step before pre-commit (includes stripping/rewrite/injection).",
        ),
    ] = False,
) -> None:
    """
    Replace destination folders with fresh copies from mcp-tools-library.
    """
    try:
        repo_root, cfg = _load(config)
    except (RepoRootError, ConfigError) as e:
        typer.secho(f"Config error: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2) from e

    specs = list(cfg.servers)
    if server is not None:
        specs = [s for s in specs if s.name == server]
        if not specs:
            typer.secho(
                f"Server not found in config: {server}", fg=typer.colors.RED, err=True
            )
            raise typer.Exit(code=2)

    typer.echo(f"Repo root: {repo_root}")
    typer.echo(f"Config:    {config}")
    typer.echo(f"Dry-run:   {dry_run}")
    typer.echo()

    for spec in specs:
        plan = plan_sync(spec)

        typer.secho(f"== {plan.server_name} ==", fg=typer.colors.CYAN)
        typer.echo(f"Source:      {plan.source}")
        typer.echo(f"Destination: {plan.destination}")
        typer.echo(f"Exists:      {plan.destination_exists}")

        try:
            execute_sync(plan, dry_run=dry_run)
            if dry_run:
                typer.secho("Planned (no changes).", fg=typer.colors.YELLOW)
            else:
                typer.secho("Synced.", fg=typer.colors.GREEN)
        except SyncError as e:
            typer.secho(f"Sync error: {e}", fg=typer.colors.RED, err=True)
            raise typer.Exit(code=1) from e

        if not dry_run and not no_strip_mcp_core_imports:
            try:
                rewrite_result = rewrite_destination_python_files(spec.destination)
                if (
                    rewrite_result.mcp_core_import_lines_removed > 0
                    or rewrite_result.mcp_tools_library_from_rewritten > 0
                    or rewrite_result.toloka_tool_import_injected > 0
                ):
                    typer.secho(
                        "Rewrote destination Python files:",
                        fg=typer.colors.YELLOW,
                    )
                    typer.echo(f"  Files scanned:                     {rewrite_result.files_scanned}")
                    typer.echo(f"  Files modified:                    {rewrite_result.files_modified}")
                    typer.echo(
                        f"  `from mcp_core import ...` removed: {rewrite_result.mcp_core_import_lines_removed}"
                    )
                    typer.echo(
                        f"  `from mcp_tools_library...` rewritten: {rewrite_result.mcp_tools_library_from_rewritten}"
                    )
                    typer.echo(
                        f"  Toloka Tool/DB import injected:     {rewrite_result.toloka_tool_import_injected}"
                    )
                else:
                    typer.echo("No destination Python rewrites needed.")
            except StripError as e:
                typer.secho(f"Strip step failed: {e}", fg=typer.colors.RED, err=True)
                raise typer.Exit(code=1) from e

        typer.echo()

    if dry_run or no_pre_commit:
        return

    target_repo_roots: set[Path] = set()
    if target_repo_root is not None:
        target_repo_roots.add(target_repo_root.resolve())
    elif cfg.target_repo_root is not None:
        target_repo_roots.add(cfg.target_repo_root)
    else:
        for spec in specs:
            try:
                if spec.target_repo_root is not None:
                    target_repo_roots.add(spec.target_repo_root)
                else:
                    target_repo_roots.add(find_target_repo_root(spec.destination))
            except PreCommitError as e:
                typer.secho(
                    f"Pre-commit root detection error: {e}", fg=typer.colors.RED, err=True
                )
                raise typer.Exit(code=2) from e

    for repo_root in sorted(target_repo_roots):
        typer.secho(f"Running pre-commit in: {repo_root}", fg=typer.colors.MAGENTA)
        try:
            run_precommit_with_retries(repo_root, max_runs=pre_commit_max_runs)
            typer.secho("pre-commit passed.", fg=typer.colors.GREEN)
        except PreCommitError as e:
            typer.secho(f"Pre-commit failed: {e}", fg=typer.colors.RED, err=True)
            raise typer.Exit(code=1) from e


def main() -> None:
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
