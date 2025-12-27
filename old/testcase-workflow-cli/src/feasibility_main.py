#!/usr/bin/env python3
"""
Test Case Feasibility Check CLI
Performs feasibility checks on test cases using Claude
"""

import sys
from pathlib import Path

import click
from dotenv import load_dotenv
from rich.console import Console

from .config import Config
from .feasibility import FeasibilityChecker

# Load environment variables
load_dotenv()

console = Console(force_terminal=True)


@click.command()
@click.argument(
    "testcase_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose output during feasibility check",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be checked without making actual calls",
)
@click.option(
    "--project-root",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Override project root directory (default: current directory)",
)
@click.option(
    "--claude-cli-path",
    type=str,
    default="claude",
    help="Path to Claude CLI executable (default: claude)",
)
@click.option(
    "--no-skip-permissions",
    is_flag=True,
    help="Don't add --dangerously-skip-permissions to Claude commands",
)
@click.option(
    "--transcript-eval-rule",
    type=str,
    help="Path to transcript evaluation rule file",
)
@click.option(
    "--no-server-start",
    is_flag=True,
    help="Skip starting the server (for parallel execution)",
)
def main(
    testcase_path: Path,
    verbose: bool,
    dry_run: bool,
    project_root: Path,
    claude_cli_path: str,
    no_skip_permissions: bool,
    transcript_eval_rule: str,
    no_server_start: bool,
) -> None:
    """
    Test Case Feasibility Check CLI

    Performs feasibility checks on a specific test case using Claude to validate
    that the test case can be successfully executed with the current agent setup.

    TESTCASE_PATH: Path to the test case JSON file to check
                   (e.g., external_teleco_agent/test_cases/TC-001.json)
    """

    # Determine project root if not provided
    if project_root is None:
        # Try to find project root by looking for known files
        current = Path.cwd()
        while current != current.parent:
            if (current / "scripts" / "testcase-workflow.sh").exists():
                project_root = current
                break
            current = current.parent

        if project_root is None:
            project_root = Path.cwd()

    # Make testcase path absolute
    if not testcase_path.is_absolute():
        testcase_path = project_root / testcase_path

    # Resolve any ".." components in the path
    testcase_path = testcase_path.resolve()

    # Validate that the test case is in the expected structure
    if not testcase_path.name.endswith(".json"):
        console.print("❌ [red]Error: Test case file must be a JSON file[/red]")
        sys.exit(1)

    if testcase_path.parent.name != "test_cases":
        console.print(
            "❌ [red]Error: Test case must be in a 'test_cases' directory[/red]"
        )
        sys.exit(1)

    # Create configuration
    config = Config(
        verbose=verbose,
        dry_run=dry_run,
        project_root=project_root,
        claude_cli_path=claude_cli_path,
        claude_skip_permissions=not no_skip_permissions,
        transcript_eval_rule=transcript_eval_rule,
        no_server_start=no_server_start,
    )

    # Show configuration in verbose mode
    if verbose:
        console.print("🔧 [bold]Configuration:[/bold]")
        console.print(f"   Project root: [green]{project_root}[/green]")
        console.print(f"   Test case: [green]{testcase_path}[/green]")
        console.print(f"   Dry run: [green]{dry_run}[/green]")
        console.print(f"   Claude CLI: [green]{claude_cli_path}[/green]")
        console.print(f"   Skip permissions: [green]{not no_skip_permissions}[/green]")

    # Header
    console.print("🔍 [bold blue]Test Case Feasibility Check[/bold blue]")
    console.print("   Version: [green]0.1.0[/green]")
    console.print(f"   Test case: [cyan]{testcase_path.name}[/cyan]")

    if dry_run:
        console.print(
            "   Mode: [yellow]DRY RUN (no actual checks will be performed)[/yellow]"
        )

    try:
        # Validate configuration
        missing_files = config.validate_paths()
        if missing_files:
            console.print(
                "⚠️  [yellow]Warning: Some configuration files are missing:[/yellow]"
            )
            for missing_file in missing_files:
                console.print(f"   • {missing_file}")
            console.print("   Continuing with available configuration...")

        # Create feasibility checker and run check
        checker = FeasibilityChecker(config)

        success = checker.check_feasibility(testcase_path)

        if success:
            console.print(
                "\n🎯 [bold green]Feasibility check completed successfully![/bold green]"
            )
            if dry_run:
                console.print("   Run without --dry-run to perform the actual check")
            else:
                console.print("   Test case appears to be feasible for execution")
            sys.exit(0)
        else:
            console.print("\n❌ [bold red]Feasibility check failed[/bold red]")
            console.print("   Check the output above for specific error details")
            sys.exit(1)

    except KeyboardInterrupt:
        console.print("\n⚠️  [yellow]Interrupted by user[/yellow]")
        sys.exit(130)  # Standard exit code for SIGINT
    except Exception as e:
        console.print(f"❌ [red]Fatal error: {e}[/red]")
        if verbose:
            import traceback

            console.print(f"[red]{traceback.format_exc()}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
