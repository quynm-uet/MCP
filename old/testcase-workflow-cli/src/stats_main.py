#!/usr/bin/env python3
"""
Test Case Evaluation Statistics CLI
Analyzes and displays evaluation statistics for test cases
"""

import sys
from pathlib import Path
from typing import Optional

import click
from dotenv import load_dotenv
from rich.console import Console

from .stats import TestCaseEvaluationAnalyzer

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
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose output during analysis",
)
@click.option(
    "--project-root",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Override project root directory (default: current directory)",
)
@click.option(
    "--output-format",
    type=click.Choice(["table", "json", "both"]),
    default="both",
    help="Output format (default: both)",
)
def main(
    agent_directory: Path,
    verbose: bool,
    project_root: Optional[Path],
    output_format: str,
) -> None:
    """
    Test Case Evaluation Statistics CLI

    Analyzes evaluation JSON files and feasibility assessments for test cases
    and displays comprehensive statistics.

    AGENT_DIRECTORY: Path to agent directory containing test_cases/ subdirectory
                    (e.g., external_teleco_agent)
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

    # Make agent directory absolute
    if not agent_directory.is_absolute():
        agent_directory = project_root / agent_directory

    # Resolve any ".." components in the path
    agent_directory = agent_directory.resolve()

    # Show configuration in verbose mode
    if verbose:
        console.print("🔧 [bold]Configuration:[/bold]")
        console.print(f"   Project root: [green]{project_root}[/green]")
        console.print(f"   Agent directory: [green]{agent_directory}[/green]")
        console.print(f"   Output format: [green]{output_format}[/green]")

    # Header
    console.print("📊 [bold blue]Test Case Evaluation Statistics[/bold blue]")
    console.print("   Version: [green]0.1.0[/green]")
    console.print(f"   Agent: [cyan]{agent_directory.name}[/cyan]")

    try:
        # Create analyzer and scan directory
        analyzer = TestCaseEvaluationAnalyzer(verbose=verbose)

        console.print(
            "\n🔍 [bold yellow]Scanning for evaluation files...[/bold yellow]"
        )

        if not analyzer.scan_agent_directory(agent_directory):
            console.print("❌ [red]Failed to scan agent directory[/red]")
            sys.exit(1)

        if not analyzer.results:
            if analyzer.feasibility_results:
                console.print(
                    "📊 [yellow]No evaluation data found, but found feasibility assessments[/yellow]"
                )
                console.print("\n🔬 [bold yellow]Feasibility Analysis:[/bold yellow]")
                analyzer.display_feasibility_table()

                console.print("\n🎯 [bold green]Analysis Complete![/bold green]")
                console.print(
                    f"   Found {len(analyzer.feasibility_results)} feasibility assessments"
                )
                sys.exit(0)
            else:
                console.print(
                    "📊 [yellow]No evaluation or feasibility data found to analyze[/yellow]"
                )
                console.print(
                    "   Looking for files matching: TC-*-evaluation.json or TC-*-feasibility.json"
                )
                console.print(f"   In directory: {agent_directory / 'test_cases'}")
                sys.exit(0)

        console.print(f"✅ Found {len(analyzer.results)} evaluation files")

        # Display results based on format preference
        if output_format in ["table", "both"]:
            console.print("\n📋 [bold yellow]Evaluation Results:[/bold yellow]")
            analyzer.display_detailed_results_table()

            # Display feasibility results if available
            if analyzer.feasibility_results:
                console.print("\n🔬 [bold yellow]Feasibility Analysis:[/bold yellow]")
                analyzer.display_feasibility_table()

        if output_format in ["both"]:
            console.print("")  # Add spacing between table and stats

        # Always show statistics (they're the main feature)
        analyzer.display_statistics()

        if output_format == "json":
            import json

            summary = analyzer.get_results_summary()
            console.print("\n📄 [bold yellow]JSON Output:[/bold yellow]")
            console.print(json.dumps(summary, indent=2))

        # Success summary
        stats = analyzer.calculate_statistics()
        console.print("\n🎯 [bold green]Analysis Complete![/bold green]")
        console.print(f"   Processed {stats.total_cases} test cases")
        if analyzer.feasibility_results:
            console.print(
                f"   Found {len(analyzer.feasibility_results)} feasibility assessments"
            )
        console.print(f"   Perfect Match Rate: {stats.perfect_match_rate:.1f}%")

        sys.exit(0)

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
