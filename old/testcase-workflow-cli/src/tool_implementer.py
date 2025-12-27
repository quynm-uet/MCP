"""Tool Definition Implementation orchestration."""

import json
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import Config

console = Console(force_terminal=True)


class ToolImplementationError(Exception):
    """Base exception for tool implementation errors."""
    pass


class ToolImplementer:
    """Orchestrates tool definition implementation using Claude."""
    
    def __init__(self, config: Config):
        self.config = config
    
    def _print_timestamp(self, message: str):
        """Print a message with current timestamp."""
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
    
    def implement_tool(self, tool_json_path: Path, app_py_path: Path) -> bool:
        """
        Implement a tool definition from JSON into app.py using Claude.
        
        Args:
            tool_json_path: Path to the tool JSON definition file
            app_py_path: Path to the target app.py file
            
        Returns:
            True if implementation completed successfully, False otherwise
        """
        implementation_start_time = time.time()
        
        console.print(f"\n🚀 [bold blue]Starting Tool Definition Implementation[/bold blue]")
        self._print_timestamp(f"📄 Tool JSON: [green]{tool_json_path}[/green]")
        self._print_timestamp(f"🎯 Target app.py: [green]{app_py_path}[/green]")
        
        # Validate files exist
        if not tool_json_path.exists():
            console.print(f"❌ [red]Tool JSON file not found: {tool_json_path}[/red]")
            return False
        
        if not app_py_path.exists():
            console.print(f"❌ [red]Target app.py file not found: {app_py_path}[/red]")
            return False
        
        # Validate configuration paths
        missing_paths = self.config.validate_paths()
        if missing_paths:
            console.print(f"❌ [red]Missing required files:[/red]")
            for path in missing_paths:
                console.print(f"   • {path}")
            return False
        
        # Extract tool name for output file naming
        tool_name = tool_json_path.stem  # e.g., "Get_Claims_EOB" from "Get_Claims_EOB.json"
        output_dir = tool_json_path.parent  # Save in the same tools directory
        implementation_json_path = output_dir / f"{tool_name}-implementation.json"
        
        console.print(f"📋 Implementation status will be saved to: [dim]{implementation_json_path}[/dim]")
        
        # Initialize implementation status tracking
        implementation_status = {
            "tool_name": tool_name,
            "tool_json_path": str(tool_json_path),
            "app_py_path": str(app_py_path),
            "implementation_started": datetime.now().isoformat(),
            "implementation_finished": False,
            "claude_execution_successful": False,
            "files_modified": []
        }
        
        try:
            # Run Claude to implement the tool
            if self._run_claude_implementation(tool_json_path, app_py_path):
                implementation_status["claude_execution_successful"] = True
                implementation_status["implementation_finished"] = True
                implementation_status["files_modified"] = [str(app_py_path)]
                
                total_duration = time.time() - implementation_start_time
                implementation_status["duration_seconds"] = total_duration
                implementation_status["implementation_completed"] = datetime.now().isoformat()
                
                self._print_timestamp(f"✅ [bold green]Tool implementation completed successfully in {self._format_duration(total_duration)}![/bold green]")
                
                console.print(f"📊 Implementation results:")
                console.print(f"   • Tool: {tool_name}")
                console.print(f"   • Modified: {app_py_path}")
                console.print(f"   • Duration: {self._format_duration(total_duration)}")
                
                # Create implementation status JSON
                self._create_implementation_status_json(implementation_json_path, implementation_status)
                
                return True
            else:
                total_duration = time.time() - implementation_start_time
                implementation_status["duration_seconds"] = total_duration
                implementation_status["error"] = "Claude execution failed"
                
                self._print_timestamp(f"❌ [red]Tool implementation failed after {self._format_duration(total_duration)}[/red]")
                
                # Create implementation status JSON even on failure
                self._create_implementation_status_json(implementation_json_path, implementation_status)
                
                return False
                
        except ToolImplementationError as e:
            total_duration = time.time() - implementation_start_time
            implementation_status["duration_seconds"] = total_duration
            implementation_status["error"] = str(e)
            
            self._print_timestamp(f"❌ [red]Tool implementation failed after {self._format_duration(total_duration)}: {e}[/red]")
            # Create implementation status JSON even on failure
            self._create_implementation_status_json(implementation_json_path, implementation_status)
            return False
        except KeyboardInterrupt:
            total_duration = time.time() - implementation_start_time
            implementation_status["duration_seconds"] = total_duration
            implementation_status["error"] = "Interrupted by user"
            
            self._print_timestamp(f"⚠️  [yellow]Tool implementation interrupted by user after {self._format_duration(total_duration)}[/yellow]")
            # Create implementation status JSON even on interruption
            self._create_implementation_status_json(implementation_json_path, implementation_status)
            return False
        except Exception as e:
            total_duration = time.time() - implementation_start_time
            implementation_status["duration_seconds"] = total_duration
            implementation_status["error"] = f"Unexpected error: {str(e)}"
            
            self._print_timestamp(f"❌ [red]Unexpected error after {self._format_duration(total_duration)}: {e}[/red]")
            if self.config.verbose:
                import traceback
                console.print(f"[red]{traceback.format_exc()}[/red]")
            # Create implementation status JSON even on error
            self._create_implementation_status_json(implementation_json_path, implementation_status)
            return False
    
    def _run_claude_implementation(self, tool_json_path: Path, app_py_path: Path) -> bool:
        """Run Claude to implement the tool definition."""
        console.print(f"\n🤖 [bold yellow]Running Claude Tool Implementation[/bold yellow]")
        self._print_timestamp("Starting Claude execution...")
        
        # Convert paths to relative for cleaner prompts
        rel_tool_json_path = tool_json_path.relative_to(self.config.project_root)
        rel_app_py_path = app_py_path.relative_to(self.config.project_root)
        
        # Build prompt text
        prompt_text = f"""implement @{rel_tool_json_path} definition in @{rel_app_py_path} select reasonable required input fields
also add custom provider with reasonable search and validation (see expected usages of tool)
be not very strict, but enough to distinguish tool calls between all test cases

also note: input_schema does not support oneOf, allOf, or anyOf at the top level

after implementation, check if integration tests are working using @test-wrapper.sh script by running:
./scripts/test-wrapper.sh {rel_app_py_path.parent.parent.name}
"""
        
        # Build Claude command
        claude_cmd = [
            self.config.claude_cli_path,
            "-p",
            prompt_text
        ]
        
        if self.config.claude_skip_permissions:
            claude_cmd.append("--dangerously-skip-permissions")
        
        # Print the actual prompt being sent to Claude
        console.print(f"[bold cyan]Claude Prompt:[/bold cyan]")
        console.print(Panel(prompt_text, title="Prompt", border_style="cyan"))
        
        if self.config.verbose:
            console.print(f"[dim]Command: {' '.join(claude_cmd)}[/dim]")
        
        if self.config.dry_run:
            console.print("[yellow]Dry run: Would execute Claude implementation command[/yellow]")
            return True
        
        return self._execute_command(claude_cmd, "Tool implementation")
    
    def _create_implementation_status_json(self, implementation_json_path: Path, implementation_status: dict) -> bool:
        """Create the implementation status JSON file."""
        console.print(f"\n📋 [bold yellow]Creating Implementation Status JSON[/bold yellow]")
        self._print_timestamp("Creating implementation status JSON...")
        
        if self.config.dry_run:
            console.print("[yellow]Dry run: Would create implementation status JSON[/yellow]")
            return True
        
        try:
            # Ensure the output directory exists
            implementation_json_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(implementation_json_path, 'w', encoding='utf-8') as f:
                json.dump(implementation_status, f, indent=2, sort_keys=True)
            
            console.print(f"✅ [green]Implementation status JSON created: {implementation_json_path.name}[/green]")
            
            # Show status summary
            console.print(f"[dim]Implementation status:[/dim]")
            status_icon = "✅" if implementation_status.get("implementation_finished", False) else "❌"
            console.print(f"[dim]  {status_icon} Implementation finished: {implementation_status.get('implementation_finished', False)}[/dim]")
            
            claude_icon = "✅" if implementation_status.get("claude_execution_successful", False) else "❌"
            console.print(f"[dim]  {claude_icon} Claude execution: {implementation_status.get('claude_execution_successful', False)}[/dim]")
            
            if implementation_status.get("files_modified"):
                console.print(f"[dim]  📝 Files modified: {len(implementation_status['files_modified'])}[/dim]")
            
            if implementation_status.get("duration_seconds"):
                duration = self._format_duration(implementation_status["duration_seconds"])
                console.print(f"[dim]  ⏱️  Duration: {duration}[/dim]")
            
            return True
            
        except Exception as e:
            console.print(f"❌ [red]Error creating implementation status JSON: {e}[/red]")
            return False
    
    def _execute_command(self, cmd: list[str], step_name: str) -> bool:
        """Execute a command and handle output."""
        cmd_start_time = time.time()
        
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn(f"[progress.description]{step_name}..."),
                console=console,
                transient=True
            ) as progress:
                task = progress.add_task("Running...", total=None)
                
                result = subprocess.run(
                    cmd,
                    capture_output=not self.config.verbose,
                    text=True,
                    cwd=self.config.project_root
                )
            
            cmd_duration = time.time() - cmd_start_time
            
            if result.returncode == 0:
                console.print(f"✅ [green]{step_name} completed successfully in {self._format_duration(cmd_duration)}[/green]")
                if not self.config.verbose and result.stdout:
                    # Show a brief summary in non-verbose mode
                    lines = result.stdout.strip().split('\n')
                    if len(lines) > 3:
                        console.print("[dim]Output preview:[/dim]")
                        for line in lines[:2]:
                            console.print(f"[dim]  {line}[/dim]")
                        console.print(f"[dim]  ... ({len(lines) - 2} more lines)[/dim]")
                return True
            else:
                console.print(f"❌ [red]{step_name} failed after {self._format_duration(cmd_duration)} (exit code: {result.returncode})[/red]")
                
                if result.stderr:
                    console.print("[red]Error output:[/red]")
                    console.print(Panel(result.stderr, title="Error", border_style="red"))
                
                if result.stdout and not self.config.verbose:
                    console.print("[yellow]Command output:[/yellow]")
                    console.print(Panel(result.stdout, title="Output", border_style="yellow"))
                
                return False
                
        except FileNotFoundError:
            cmd_duration = time.time() - cmd_start_time
            console.print(f"❌ [red]Command not found after {self._format_duration(cmd_duration)}: {cmd[0]}[/red]")
            if cmd[0] == "claude":
                console.print("   Make sure Claude CLI is installed and in your PATH")
            return False
        except subprocess.SubprocessError as e:
            cmd_duration = time.time() - cmd_start_time
            console.print(f"❌ [red]{step_name} failed after {self._format_duration(cmd_duration)}: {e}[/red]")
            return False 