#!/usr/bin/env python3
"""
Tool Definition Implementation CLI
Automates tool definition implementation from JSON into app.py files using Claude
"""

import sys
from pathlib import Path
from typing import Optional

import click
from dotenv import load_dotenv
from rich.console import Console

from .config import Config
from .tool_implementer import ToolImplementer

# Load environment variables
load_dotenv()

console = Console(force_terminal=True)


def derive_app_py_path(tool_json_path: Path) -> Path:
    """Derive app.py path from tool JSON path.
    
    Args:
        tool_json_path: Path to tool JSON file (e.g., agent/tools/Tool.json)
        
    Returns:
        Path to corresponding app.py file (e.g., agent/src/app.py)
    """
    tool_dir = tool_json_path.parent  # Get tools directory
    agent_dir = tool_dir.parent       # Get agent directory
    return agent_dir / "src" / "app.py"


@click.command()
@click.argument(
    "tool_json",
    type=click.Path(exists=True, path_type=Path),
    required=True,
)
@click.argument(
    "app_py",
    type=click.Path(path_type=Path),
    required=False,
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
def main(
    tool_json: Path,
    app_py: Optional[Path],
    verbose: bool,
    dry_run: bool,
    project_root: Optional[Path],
    claude_path: str,
    no_skip_permissions: bool,
) -> None:
    """
    Tool Definition Implementation CLI
    
    Implements a tool definition from JSON into an app.py file using Claude.
    
    The command runs Claude once with a structured prompt to:
    1. Parse the tool JSON file and understand its structure
    2. Add the tool definition to the get_all_tools() function in app.py
    3. Select reasonable required input fields
    4. Create a custom response provider for test case distinction
    5. Ensure flexible but distinguishable implementation
    
    TOOL_JSON: Path to the tool JSON definition file (e.g., external_healthcare2_agent/tools/Get_Claims_EOB.json)
    APP_PY: Optional path to the target app.py file. If not provided, will be auto-derived from tool path
            (e.g., agent/tools/Tool.json -> agent/src/app.py)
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
    
    # Validate tool JSON file pattern
    if not tool_json.name.endswith(".json"):
        console.print("❌ [red]Error: Tool JSON file must have .json extension[/red]")
        console.print(f"   Given: {tool_json.name}")
        raise click.Abort()
    
    # Auto-derive app.py path if not provided
    app_py_was_derived = False
    if app_py is None:
        app_py = derive_app_py_path(tool_json)
        app_py_was_derived = True
        console.print(f"🔍 [blue]Auto-derived app.py path: {app_py}[/blue]")
    
    # Validate app.py file pattern
    if not app_py.name == "app.py":
        console.print("❌ [red]Error: Target file must be named 'app.py'[/red]")
        console.print(f"   Given: {app_py.name}")
        raise click.Abort()
    
    # Create configuration
    config = Config(
        verbose=verbose,
        dry_run=dry_run,
        project_root=project_root,
        claude_cli_path=claude_path,
        claude_skip_permissions=not no_skip_permissions,
    )
    
    # Show configuration in verbose mode
    if verbose:
        console.print("🔧 [bold]Configuration:[/bold]")
        console.print(f"   Project root: [green]{config.project_root}[/green]")
        console.print(f"   Claude CLI: [green]{config.claude_cli_path}[/green]")
        console.print(f"   Skip permissions: [green]{config.claude_skip_permissions}[/green]")
        console.print(f"   Tool JSON: [green]{tool_json}[/green]")
        
        # Show auto-derived message in verbose mode if applicable
        if app_py_was_derived:
            console.print(f"   Target app.py: [green]{app_py}[/green] [dim](auto-derived)[/dim]")
        else:
            console.print(f"   Target app.py: [green]{app_py}[/green]")
        
        if dry_run:
            console.print("   [yellow]DRY RUN MODE - No commands will be executed[/yellow]")
    
    # Validate paths
    missing_paths = config.validate_paths()
    if missing_paths:
        console.print("❌ [red]Missing required files:[/red]")
        for path in missing_paths:
            console.print(f"   • {path}")
        console.print(f"\nMake sure you're running from the project root: {config.project_root}")
        raise click.Abort()
    
    # Make paths absolute for consistent handling
    if not tool_json.is_absolute():
        tool_json = config.project_root / tool_json
    if not app_py.is_absolute():
        app_py = config.project_root / app_py
    
    # Resolve any ".." components in the paths
    tool_json = tool_json.resolve()
    app_py = app_py.resolve()
    
    # Check if derived app.py exists
    if not app_py.exists():
        console.print(f"❌ [red]Target app.py file not found: {app_py}[/red]")
        if app_py_was_derived:
            console.print("   [yellow]This path was auto-derived from the tool JSON path.[/yellow]")
            console.print("   [yellow]Expected structure: agent/tools/Tool.json -> agent/src/app.py[/yellow]")
            console.print("   [yellow]You can specify the app.py path explicitly as the second argument.[/yellow]")
        raise click.Abort()
    
    # Run the tool implementation
    console.print(f"🚀 [bold blue]Tool Definition Implementation CLI[/bold blue]")
    console.print(f"   Version: [green]0.1.0[/green]")
    
    try:
        implementer = ToolImplementer(config)
        success = implementer.implement_tool(tool_json, app_py)
        
        if success:
            console.print(f"\n🎉 [bold green]Tool implementation completed successfully![/bold green]")
            console.print(f"📁 Check the following locations for generated files:")
            console.print(f"   • Modified: {app_py}")
            
            # Show expected output file location
            tool_name = tool_json.stem
            output_dir = tool_json.parent.parent / "test_cases"
            implementation_json = output_dir / f"{tool_name}-implementation.json"
            console.print(f"   • Status JSON: {implementation_json}")
            
            sys.exit(0)
        else:
            console.print(f"\n💥 [bold red]Tool implementation failed![/bold red]")
            console.print("   Check the error messages above for details.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        console.print(f"\n⚠️  [yellow]Interrupted by user[/yellow]")
        sys.exit(130)  # Standard exit code for SIGINT
    except Exception as e:
        console.print(f"❌ [red]Fatal error: {e}[/red]")
        if verbose:
            import traceback
            console.print(f"[red]{traceback.format_exc()}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main() 