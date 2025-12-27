"""Feasibility check for test cases."""

import subprocess
import time
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import Config

console = Console(force_terminal=True)


class FeasibilityError(Exception):
    """Base exception for feasibility check errors."""

    pass


class FeasibilityChecker:
    """Performs feasibility checks on test cases."""

    def __init__(self, config: Config):
        self.config = config

    def _print_timestamp(self, message: str):
        """Print a message with current timestamp."""
        from datetime import datetime

        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        console.print(f"🕐 [dim]{current_time}[/dim] {message}")

    def _format_duration(self, seconds: float) -> str:
        """Format duration in seconds to a human-readable string."""
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}m"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}h"

    def check_feasibility(self, testcase_path: Path) -> bool:
        """
        Perform feasibility check on a test case.

        Args:
            testcase_path: Path to the test case JSON file

        Returns:
            True if feasibility check completed successfully, False otherwise
        """
        console.print("\n🔍 [bold yellow]Feasibility Check[/bold yellow]")
        self._print_timestamp("Starting feasibility check...")

        # Validate test case exists
        if not testcase_path.exists():
            console.print(f"❌ [red]Test case file not found: {testcase_path}[/red]")
            return False

        # Validate configuration paths
        missing_paths = self.config.validate_paths()
        if missing_paths:
            console.print("❌ [red]Missing required files:[/red]")
            for path in missing_paths:
                console.print(f"   • {path}")
            return False

        # Determine agent directory and construct paths to tool definitions and instructions
        agent_dir = testcase_path.parent.parent  # Go up from test_cases/ to agent root
        app_py_path = agent_dir / "src" / "app.py"
        main_part1_path = agent_dir / "src" / "main_part1.py"
        main_part2_path = agent_dir / "src" / "main_part2.py"
        instruction_txt_path = agent_dir / "instruction.txt"

        # Determine which tool definition files exist and use them
        tool_definition_files = []
        if app_py_path.exists():
            tool_definition_files.append(
                app_py_path.relative_to(self.config.project_root)
            )
        else:
            # Check for main_part1.py and main_part2.py
            if main_part1_path.exists():
                tool_definition_files.append(
                    main_part1_path.relative_to(self.config.project_root)
                )
            if main_part2_path.exists():
                tool_definition_files.append(
                    main_part2_path.relative_to(self.config.project_root)
                )

            # If neither app.py nor main_part files exist, exit with error
            if not tool_definition_files:
                console.print(
                    f"❌ [red]No tool definition files found in {agent_dir / 'src'}[/red]"
                )
                console.print(
                    "   Expected one of: app.py, main_part1.py, main_part2.py"
                )
                return False

        # Convert instruction path to relative for cleaner prompts
        rel_instruction_txt_path = instruction_txt_path.relative_to(
            self.config.project_root
        )

        # Build prompt text for feasibility check (without transcript)
        rel_testcase_path = testcase_path.relative_to(self.config.project_root)

        # Create tool definitions reference string
        if len(tool_definition_files) == 1:
            tool_def_text = f"@{tool_definition_files[0]}"
        else:
            tool_def_text = " and ".join(f"@{f}" for f in tool_definition_files)

        prompt_text = (
            f"Run feasibility check using @{self.config.transcript_eval_rule}. "
            f"Tool definitions are in {tool_def_text} and instructions are in @{rel_instruction_txt_path}. "
            f"Test case to check: {rel_testcase_path}"
        )

        # Build Claude command for feasibility check
        claude_cmd = [self.config.claude_cli_path, "-p", prompt_text]

        if self.config.claude_skip_permissions:
            claude_cmd.append("--dangerously-skip-permissions")

        # Print the actual prompt being sent to Claude
        console.print("[bold cyan]Claude Prompt:[/bold cyan]")
        console.print(
            Panel(prompt_text, title="Feasibility Check Prompt", border_style="cyan")
        )

        if self.config.verbose:
            console.print(f"[dim]Command: {' '.join(claude_cmd)}[/dim]")

        if self.config.dry_run:
            console.print(
                "[yellow]Dry run: Would execute Claude feasibility check command[/yellow]"
            )
            return True

        return self._execute_command(claude_cmd, "Feasibility check")

    def _execute_command(self, cmd: list[str], step_name: str) -> bool:
        """Execute a command and handle output."""
        cmd_start_time = time.time()

        try:
            with Progress(
                SpinnerColumn(),
                TextColumn(f"[progress.description]{step_name}..."),
                console=console,
                transient=True,
            ) as progress:
                progress.add_task("Running...", total=None)

                result = subprocess.run(
                    cmd,
                    capture_output=not self.config.verbose,
                    text=True,
                    cwd=self.config.project_root,
                    timeout=600,  # 10 minutes
                )

            cmd_duration = time.time() - cmd_start_time

            if result.returncode == 0:
                console.print(
                    f"✅ [green]{step_name} completed successfully in {self._format_duration(cmd_duration)}[/green]"
                )
                if not self.config.verbose and result.stdout:
                    # Show a brief summary in non-verbose mode
                    lines = result.stdout.strip().split("\n")
                    if len(lines) > 3:
                        console.print("[dim]Output preview:[/dim]")
                        for line in lines[:2]:
                            console.print(f"[dim]  {line}[/dim]")
                        console.print(f"[dim]  ... ({len(lines) - 2} more lines)[/dim]")
                return True
            else:
                console.print(
                    f"❌ [red]{step_name} failed after {self._format_duration(cmd_duration)} (exit code: {result.returncode})[/red]"
                )

                if result.stderr:
                    console.print("[red]Error output:[/red]")
                    console.print(
                        Panel(result.stderr, title="Error", border_style="red")
                    )

                if result.stdout and not self.config.verbose:
                    console.print("[yellow]Command output:[/yellow]")
                    console.print(
                        Panel(result.stdout, title="Output", border_style="yellow")
                    )

                return False

        except FileNotFoundError:
            cmd_duration = time.time() - cmd_start_time
            console.print(
                f"❌ [red]Command not found after {self._format_duration(cmd_duration)}: {cmd[0]}[/red]"
            )
            if cmd[0] == "claude":
                console.print("   Make sure Claude CLI is installed and in your PATH")
            return False
        except subprocess.SubprocessError as e:
            cmd_duration = time.time() - cmd_start_time
            console.print(
                f"❌ [red]{step_name} failed after {self._format_duration(cmd_duration)}: {e}[/red]"
            )
            return False
