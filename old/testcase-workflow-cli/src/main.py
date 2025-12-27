#!/usr/bin/env python3
"""
Test Case Improvement Workflow CLI
Automates the three-step test case improvement process
"""

import sys
from pathlib import Path
from typing import Optional

import click
from dotenv import load_dotenv
from rich.console import Console

from .config import Config
from .workflow import TestCaseWorkflow

# Load environment variables
load_dotenv()

console = Console(force_terminal=True)


@click.command()
@click.argument(
    "testcase",
    type=click.Path(exists=True, path_type=Path),
    required=True,
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose output for all commands",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be executed without running commands",
)
@click.option(
    "--project-root",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Override project root directory (default: current directory)",
)
@click.option(
    "--claude-path",
    default="claude",
    help="Path to Claude CLI executable (default: 'claude')",
)
@click.option(
    "--no-skip-permissions",
    is_flag=True,
    help="Don't add --dangerously-skip-permissions to Claude commands",
)
@click.option(
    "--implement-tools",
    is_flag=True,
    help="Automatically implement missing tools before running workflow",
)
@click.option(
    "--improve-testcase",
    is_flag=True,
    help="Improve the test case before running workflow",
)
@click.option(
    "--transcript-eval-rule",
    type=click.Path(path_type=Path),
    help="Override the default transcript evaluation rule file",
)
@click.option(
    "--no-server-start",
    is_flag=True,
    help="Don't start the server (assume it's already running)",
)
def main(
    testcase: Path,
    verbose: bool,
    dry_run: bool,
    project_root: Optional[Path],
    claude_path: str,
    no_skip_permissions: bool,
    implement_tools: bool,
    improve_testcase: bool,
    transcript_eval_rule: Optional[Path],
    no_server_start: bool,
) -> None:
    """
    Test Case Improvement Workflow CLI

    Automates the three-step process for improving test cases:
    1. Run Claude to improve the test case
    2. Execute the test case and generate transcript
    3. Run Claude to evaluate the transcript

    TESTCASE: Path to the test case JSON file (e.g., external_teleco_agent/test_cases/TC-053.json)
    """

    # Determine project root
    if project_root is None:
        # Default to current directory, but we should be running from project root
        project_root = Path.cwd()

        # Try to find project root by looking for known files
        current = Path.cwd()
        while current != current.parent:
            if (current / "scripts" / "cli_wrapper.sh").exists():
                project_root = current
                break
            current = current.parent

    # Validate test case file pattern
    if not testcase.name.startswith("TC-") or not testcase.name.endswith(".json"):
        console.print(
            "❌ [red]Error: Test case file must follow pattern 'TC-*.json'[/red]"
        )
        console.print(f"   Given: {testcase.name}")
        raise click.Abort()

    # Create configuration
    config = Config(
        verbose=verbose,
        dry_run=dry_run,
        implement_tools=implement_tools,
        improve_testcase=improve_testcase,
        project_root=project_root,
        claude_cli_path=claude_path,
        claude_skip_permissions=not no_skip_permissions,
        override_transcript_eval_rule=transcript_eval_rule,
        no_server_start=no_server_start,
    )

    # Show configuration in verbose mode
    if verbose:
        console.print("🔧 [bold]Configuration:[/bold]")
        console.print(f"   Project root: [green]{config.project_root}[/green]")
        console.print(f"   Claude CLI: [green]{config.claude_cli_path}[/green]")
        console.print(
            f"   Skip permissions: [green]{config.claude_skip_permissions}[/green]"
        )
        console.print(f"   Test case: [green]{testcase}[/green]")
        console.print(f"   Improve test case: [green]{improve_testcase}[/green]")
        console.print(f"   Implement tools: [green]{implement_tools}[/green]")

        if transcript_eval_rule:
            console.print(
                f"   Override transcript eval rule: [green]{transcript_eval_rule}[/green]"
            )

        if dry_run:
            console.print(
                "   [yellow]DRY RUN MODE - No commands will be executed[/yellow]"
            )

    # Validate paths
    missing_paths = config.validate_paths()
    if missing_paths:
        console.print("❌ [red]Missing required files:[/red]")
        for path in missing_paths:
            console.print(f"   • {path}")
        console.print(
            f"\nMake sure you're running from the project root: {config.project_root}"
        )
        raise click.Abort()

    # Make testcase path absolute for consistent handling
    if not testcase.is_absolute():
        testcase = config.project_root / testcase

    # Resolve any ".." components in the path
    testcase = testcase.resolve()

    # Run the workflow
    console.print("🚀 [bold blue]Test Case Improvement Workflow CLI[/bold blue]")
    console.print("   Version: [green]0.1.0[/green]")

    try:
        workflow = TestCaseWorkflow(config)
        success = workflow.run_workflow(testcase)

        if success:
            console.print(
                "\n🎉 [bold green]All steps completed successfully![/bold green]"
            )
            console.print("📁 Check the test case directory for generated files:")
            console.print(f"   • {testcase.parent}")
            sys.exit(0)
        else:
            console.print("\n💥 [bold red]Workflow failed![/bold red]")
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
