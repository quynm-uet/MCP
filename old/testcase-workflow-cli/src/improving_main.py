#!/usr/bin/env python3
"""
Test Case Improvement CLI
Analyzes evaluation results and improves agent components using Claude
"""

import sys
from pathlib import Path
from typing import Optional

import click
from dotenv import load_dotenv
from rich.console import Console

from .config import Config
from .improving import TestCaseImprover

# Load environment variables
load_dotenv()

console = Console(force_terminal=True)


@click.command()
@click.argument(
    "agent_directory",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    required=True,
)
@click.option(
    "--improve-instruction",
    is_flag=True,
    help="Improve agent instructions based on evaluation results",
)
@click.option(
    "--improve-tools-description",
    is_flag=True,
    help="Improve tool descriptions based on evaluation results",
)
@click.option(
    "--improve-testcase",
    is_flag=True,
    help="Improve test cases based on evaluation results",
)
@click.option(
    "--list",
    type=str,
    help="Comma-separated list of test case numbers to process (e.g., 1,2,3)",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose output during analysis and improvement",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be improved without making actual changes",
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
def main(
    agent_directory: Path,
    improve_instruction: bool,
    improve_tools_description: bool,
    improve_testcase: bool,
    list: Optional[str],
    verbose: bool,
    dry_run: bool,
    project_root: Optional[Path],
    claude_cli_path: str,
    no_skip_permissions: bool,
) -> None:
    """
    Test Case Improvement CLI

    Analyzes evaluation JSON files and evaluation reports for test cases, then uses Claude
    to improve agent instructions, tool descriptions, or test cases based on the findings.

    AGENT_DIRECTORY: Path to agent directory containing test_cases/ subdirectory
                    (e.g., external_teleco_agent)

    At least one improvement type must be specified:
    --improve-instruction, --improve-tools-description, or --improve-testcase
    """

    # Validate that at least one improvement type is specified
    if not any([improve_instruction, improve_tools_description, improve_testcase]):
        console.print(
            "❌ [red]Error: At least one improvement type must be specified[/red]"
        )
        console.print("   Use one or more of:")
        console.print("   • --improve-instruction")
        console.print("   • --improve-tools-description")
        console.print("   • --improve-testcase")
        sys.exit(1)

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

    # Make agent directory absolute
    if not agent_directory.is_absolute():
        agent_directory = project_root / agent_directory

    # Resolve any ".." components in the path
    agent_directory = agent_directory.resolve()

    # Parse test case numbers if provided
    test_case_list = None
    if list:
        numbers = [num.strip() for num in list.split(",")]
        test_case_list = []
        # Validate format and convert to TC- format
        for num in numbers:
            try:
                # Validate it's a positive integer
                num_int = int(num)
                if num_int <= 0:
                    raise ValueError("Must be positive")
                # Format with TC- prefix and leading zeros
                test_case_list.append(f"TC-{num_int:03d}")
            except ValueError:
                console.print(f"❌ [red]Invalid test case number: {num}[/red]")
                console.print(
                    "   Test case numbers should be positive integers: 1, 2, 3, etc."
                )
                sys.exit(1)

    # Create configuration
    config = Config(
        verbose=verbose,
        dry_run=dry_run,
        project_root=project_root,
        claude_cli_path=claude_cli_path,
        claude_skip_permissions=not no_skip_permissions,
    )

    # Show configuration in verbose mode
    if verbose:
        console.print("🔧 [bold]Configuration:[/bold]")
        console.print(f"   Project root: [green]{project_root}[/green]")
        console.print(f"   Agent directory: [green]{agent_directory}[/green]")
        console.print(f"   Improve instruction: [green]{improve_instruction}[/green]")
        console.print(
            f"   Improve tools description: [green]{improve_tools_description}[/green]"
        )
        console.print(f"   Improve testcase: [green]{improve_testcase}[/green]")
        if test_case_list:
            console.print(f"   Test cases: [green]{', '.join(test_case_list)}[/green]")
        console.print(f"   Dry run: [green]{dry_run}[/green]")
        console.print(f"   Claude CLI: [green]{claude_cli_path}[/green]")
        console.print(f"   Skip permissions: [green]{not no_skip_permissions}[/green]")

    # Header
    console.print("🔧 [bold blue]Test Case Improvement System[/bold blue]")
    console.print("   Version: [green]0.1.0[/green]")
    console.print(f"   Agent: [cyan]{agent_directory.name}[/cyan]")

    if dry_run:
        console.print("   Mode: [yellow]DRY RUN (no changes will be made)[/yellow]")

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

        # Create improver and run analysis
        improver = TestCaseImprover(config, verbose=verbose)

        console.print("\n🔍 [bold yellow]Analyzing evaluation results...[/bold yellow]")

        success = improver.scan_and_improve(
            agent_dir=agent_directory,
            improve_instruction=improve_instruction,
            improve_tools_description=improve_tools_description,
            improve_testcase=improve_testcase,
            test_case_numbers=test_case_list,
        )

        if success:
            console.print(
                "\n🎯 [bold green]Improvement process completed successfully![/bold green]"
            )
            if dry_run:
                console.print("   Run without --dry-run to apply the changes")
            else:
                console.print("   Changes have been applied to the agent components")
            sys.exit(0)
        else:
            console.print("\n❌ [bold red]Improvement process failed[/bold red]")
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
