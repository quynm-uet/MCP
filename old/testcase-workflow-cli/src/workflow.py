"""Test Case Improvement Workflow orchestration."""

import json
import subprocess
import time
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import Config
from .tool_implementer import ToolImplementer

console = Console(force_terminal=True)


class WorkflowError(Exception):
    """Base exception for workflow errors."""

    pass


class TestCaseWorkflow:
    """Orchestrates the three-step test case improvement workflow."""

    def __init__(self, config: Config):
        self.config = config

    def _extract_tools_from_testcase(self, testcase_path: Path) -> list[str]:
        """Extract tools_sequence from a test case JSON file."""
        try:
            with open(testcase_path, "r", encoding="utf-8") as f:
                testcase_data = json.load(f)

            # Extract tools from execution_flow.tools_sequence
            execution_flow = testcase_data.get("execution_flow", {})
            tools_sequence = execution_flow.get("tools_sequence", [])

            # Return unique tools (remove duplicates while preserving order)
            unique_tools = []
            for tool in tools_sequence:
                if tool and tool not in unique_tools:
                    unique_tools.append(tool)

            return unique_tools

        except Exception as e:
            console.print(f"❌ [red]Error reading test case {testcase_path}: {e}[/red]")
            return []

    def _is_tool_implemented(self, tool_name: str, agent_dir: Path) -> bool:
        """Check if a tool is implemented by looking for implementation or inconsistencies files."""
        tools_dir = agent_dir / "tools"

        if not tools_dir.exists():
            return False

        # Check for implementation file
        implementation_file = tools_dir / f"{tool_name}-implementation.json"
        if implementation_file.exists():
            return True

        # Check for inconsistencies file
        inconsistencies_file = tools_dir / f"{tool_name}_inconsistencies.md"
        if inconsistencies_file.exists():
            return True

        return False

    def _check_and_implement_missing_tools(self, testcase_path: Path) -> bool:
        """Check if all required tools are implemented and implement missing ones."""
        if not self.config.implement_tools:
            return True  # Skip if not enabled

        console.print(
            "\n🔧 [bold yellow]Step 0: Checking Tool Implementation[/bold yellow]"
        )
        self._print_timestamp("Checking required tools...")

        # Extract required tools
        required_tools = self._extract_tools_from_testcase(testcase_path)
        if not required_tools:
            console.print("✅ [green]No tools required for this test case[/green]")
            return True

        console.print(f"🔍 [blue]Required tools: {', '.join(required_tools)}[/blue]")

        # Determine agent directory
        agent_dir = testcase_path.parent.parent  # Go up from test_cases/ to agent root

        # Check which tools are missing
        missing_tools = []
        implemented_tools = []

        for tool in required_tools:
            if self._is_tool_implemented(tool, agent_dir):
                implemented_tools.append(tool)
            else:
                missing_tools.append(tool)

        if implemented_tools:
            console.print(
                f"✅ [green]Already implemented: {', '.join(implemented_tools)}[/green]"
            )

        if not missing_tools:
            console.print(
                "✅ [green]All required tools are already implemented[/green]"
            )
            return True

        console.print(f"⚠️  [yellow]Missing tools: {', '.join(missing_tools)}[/yellow]")

        if self.config.dry_run:
            console.print("[yellow]Dry run: Would implement missing tools[/yellow]")
            return True

        # Implement missing tools
        tool_implementer = ToolImplementer(self.config)
        tools_dir = agent_dir / "tools"
        app_py_path = agent_dir / "src" / "app.py"

        success_count = 0
        failed_tools = []

        for tool in missing_tools:
            tool_json_path = tools_dir / f"{tool}.json"

            if not tool_json_path.exists():
                console.print(
                    f"⚠️  [yellow]Tool definition file not found: {tool_json_path}[/yellow]"
                )
                console.print(f"   Skipping implementation of {tool}")
                failed_tools.append(tool)
                continue

            console.print(f"\n🔨 [blue]Implementing tool: {tool}[/blue]")

            if tool_implementer.implement_tool(tool_json_path, app_py_path):
                success_count += 1
                console.print(f"✅ [green]Successfully implemented {tool}[/green]")
            else:
                failed_tools.append(tool)
                console.print(f"❌ [red]Failed to implement {tool}[/red]")

        # Summary
        console.print("\n📊 [bold]Tool Implementation Summary:[/bold]")
        console.print(f"   • Required: {len(required_tools)}")
        console.print(f"   • Already implemented: {len(implemented_tools)}")
        console.print(f"   • Newly implemented: {success_count}")
        console.print(f"   • Failed: {len(failed_tools)}")

        if failed_tools:
            console.print(
                f"⚠️  [yellow]Failed to implement: {', '.join(failed_tools)}[/yellow]"
            )
            console.print(
                "   The workflow will continue, but these tools may not work properly."
            )

        return True  # Continue workflow even if some tools failed to implement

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

    def run_workflow(self, testcase_path: Path) -> bool:
        """
        Run the complete three-step workflow for a test case.

        Args:
            testcase_path: Path to the test case JSON file

        Returns:
            True if all steps completed successfully, False otherwise
        """
        workflow_start_time = time.time()

        console.print(
            "\n🚀 [bold blue]Starting Test Case Improvement Workflow[/bold blue]"
        )
        self._print_timestamp(f"📁 Test Case: [green]{testcase_path}[/green]")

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

        # Extract test case ID for transcript naming
        test_case_id = testcase_path.stem  # e.g., "TC-053" from "TC-053.json"
        transcript_path = testcase_path.parent / f"{test_case_id}-transcript.txt"

        console.print(f"📄 Expected transcript: [dim]{transcript_path}[/dim]")

        # Initialize workflow status tracking
        workflow_status = {
            "improvement_finished": False,
            "transcript_created": False,
            "evaluation_finished": False,
            "evaluation_result_valid": False,
        }

        workflow_json_path = testcase_path.parent / f"{test_case_id}-workflow.json"
        evaluation_json_path = testcase_path.parent / f"{test_case_id}-evaluation.json"

        try:
            # Step 0: Check and implement missing tools (if enabled)
            if self.config.implement_tools:
                step0_start = time.time()
                if self._check_and_implement_missing_tools(testcase_path):
                    step0_duration = time.time() - step0_start
                    console.print(
                        f"⏱️  [green]Step 0 completed in {self._format_duration(step0_duration)}[/green]"
                    )
                else:
                    step0_duration = time.time() - step0_start
                    console.print(
                        f"⏱️  [red]Step 0 failed after {self._format_duration(step0_duration)}[/red]"
                    )
                    raise WorkflowError("Tool implementation check failed")

            # Step 1: Improve test case
            if self.config.improve_testcase:
                step1_start = time.time()
                if self._step1_improve_testcase(testcase_path):
                    workflow_status["improvement_finished"] = True
                    step1_duration = time.time() - step1_start
                    console.print(
                        f"⏱️  [green]Step 1 completed in {self._format_duration(step1_duration)}[/green]"
                    )
                else:
                    step1_duration = time.time() - step1_start
                    console.print(
                        f"⏱️  [red]Step 1 failed after {self._format_duration(step1_duration)}[/red]"
                    )
                    raise WorkflowError("Test case improvement failed")

            # Step 2: Execute test case
            step2_start = time.time()
            if self._step2_execute_testcase(testcase_path):
                workflow_status["transcript_created"] = transcript_path.exists()
                step2_duration = time.time() - step2_start
                console.print(
                    f"⏱️  [green]Step 2 completed in {self._format_duration(step2_duration)}[/green]"
                )
            else:
                step2_duration = time.time() - step2_start
                console.print(
                    f"⏱️  [red]Step 2 failed after {self._format_duration(step2_duration)}[/red]"
                )
                raise WorkflowError("Test case execution failed")

            # Step 3: Evaluate transcript
            step3_start = time.time()
            if self._step3_evaluate_transcript(transcript_path):
                workflow_status["evaluation_finished"] = True
                step3_duration = time.time() - step3_start
                console.print(
                    f"⏱️  [green]Step 3 completed in {self._format_duration(step3_duration)}[/green]"
                )
            else:
                step3_duration = time.time() - step3_start
                console.print(
                    f"⏱️  [red]Step 3 failed after {self._format_duration(step3_duration)}[/red]"
                )
                raise WorkflowError("Transcript evaluation failed")

            # Step 4: Validate evaluation.json was created and has correct format
            step4_start = time.time()
            if self._validate_evaluation_json(evaluation_json_path):
                workflow_status["evaluation_result_valid"] = True
                step4_duration = time.time() - step4_start
                console.print(
                    f"⏱️  [green]Step 4 completed in {self._format_duration(step4_duration)}[/green]"
                )
            else:
                step4_duration = time.time() - step4_start
                console.print(
                    f"⏱️  [red]Step 4 failed after {self._format_duration(step4_duration)}[/red]"
                )
                raise WorkflowError("Evaluation JSON validation failed")

            # Step 5: Create workflow status JSON
            step5_start = time.time()
            self._create_workflow_status_json(workflow_json_path, workflow_status)
            step5_duration = time.time() - step5_start
            console.print(
                f"⏱️  [green]Step 5 completed in {self._format_duration(step5_duration)}[/green]"
            )

            # Calculate and display total workflow duration
            total_duration = time.time() - workflow_start_time
            self._print_timestamp(
                f"✅ [bold green]Workflow completed successfully in {self._format_duration(total_duration)}![/bold green]"
            )

            console.print("📊 Generated files:")
            if transcript_path.exists():
                console.print(f"   • {transcript_path}")

            evaluation_report_path = (
                testcase_path.parent / f"{test_case_id}-evaluation-report.md"
            )
            if evaluation_report_path.exists():
                console.print(f"   • {evaluation_report_path}")

            if evaluation_json_path.exists():
                console.print(f"   • {evaluation_json_path}")

            if workflow_json_path.exists():
                console.print(f"   • {workflow_json_path}")

            return True

        except WorkflowError as e:
            total_duration = time.time() - workflow_start_time
            self._print_timestamp(
                f"❌ [red]Workflow failed after {self._format_duration(total_duration)}: {e}[/red]"
            )
            # Create workflow status JSON even on failure to track partial progress
            self._create_workflow_status_json(workflow_json_path, workflow_status)
            return False
        except KeyboardInterrupt:
            total_duration = time.time() - workflow_start_time
            self._print_timestamp(
                f"⚠️  [yellow]Workflow interrupted by user after {self._format_duration(total_duration)}[/yellow]"
            )
            # Create workflow status JSON even on interruption to track partial progress
            self._create_workflow_status_json(workflow_json_path, workflow_status)
            return False
        except Exception as e:
            total_duration = time.time() - workflow_start_time
            self._print_timestamp(
                f"❌ [red]Unexpected error after {self._format_duration(total_duration)}: {e}[/red]"
            )
            if self.config.verbose:
                import traceback

                console.print(f"[red]{traceback.format_exc()}[/red]")
            # Create workflow status JSON even on error to track partial progress
            self._create_workflow_status_json(workflow_json_path, workflow_status)
            return False

    def _step1_improve_testcase(self, testcase_path: Path) -> bool:
        """Step 1: Run Claude to improve the test case."""
        console.print("\n📝 [bold yellow]Step 1: Improving Test Case[/bold yellow]")
        self._print_timestamp("Starting test case improvement...")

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

        # Convert paths to relative for cleaner prompts
        rel_testcase_path = testcase_path.relative_to(self.config.project_root)
        rel_instruction_txt_path = instruction_txt_path.relative_to(
            self.config.project_root
        )

        # Create tool definitions reference string
        if len(tool_definition_files) == 1:
            tool_def_text = f"@{tool_definition_files[0]}"
        else:
            tool_def_text = " and ".join(f"@{f}" for f in tool_definition_files)

        # Build prompt text
        prompt_text = f"improve @{rel_testcase_path} using @{self.config.testcase_improvement_rule}. Tool definitions are in {tool_def_text} and instructions are in @{rel_instruction_txt_path}"

        # Build Claude command with tool definitions and instructions context
        claude_cmd = [self.config.claude_cli_path, "-p", prompt_text]

        if self.config.claude_skip_permissions:
            claude_cmd.append("--dangerously-skip-permissions")

        # Print the actual prompt being sent to Claude
        console.print("[bold cyan]Claude Prompt:[/bold cyan]")
        console.print(Panel(prompt_text, title="Prompt", border_style="cyan"))

        if self.config.verbose:
            console.print(f"[dim]Command: {' '.join(claude_cmd)}[/dim]")

        if self.config.dry_run:
            console.print(
                "[yellow]Dry run: Would execute Claude improvement command[/yellow]"
            )
            return True

        return self._execute_command(claude_cmd, "Test case improvement")

    def _step2_execute_testcase(self, testcase_path: Path) -> bool:
        """Step 2: Execute the test case using CLI wrapper."""
        console.print("\n🔧 [bold yellow]Step 2: Executing Test Case[/bold yellow]")
        self._print_timestamp("Starting test case execution...")

        # Build CLI wrapper command - use relative path from project root
        wrapper_path = self.config.get_absolute_path(self.config.cli_wrapper_script)

        # Make testcase path relative to project root for the CLI wrapper
        try:
            relative_testcase_path = testcase_path.relative_to(self.config.project_root)
        except ValueError:
            # If testcase_path is not under project_root, use absolute path
            relative_testcase_path = testcase_path

        cli_cmd = [str(wrapper_path), "-s", str(relative_testcase_path)]

        # Add --no-server-start flag if configured
        if self.config.no_server_start:
            cli_cmd.append("--no-server-start")

        if self.config.verbose:
            console.print(f"[dim]Command: {' '.join(cli_cmd)}[/dim]")

        if self.config.dry_run:
            console.print("[yellow]Dry run: Would execute CLI wrapper command[/yellow]")
            return True

        # Change to project root for execution
        original_cwd = Path.cwd()
        try:
            import os

            os.chdir(self.config.project_root)
            return self._execute_command(cli_cmd, "Test case execution")
        finally:
            os.chdir(original_cwd)

    def _step3_evaluate_transcript(self, transcript_path: Path) -> bool:
        """Step 3: Evaluate the generated transcript."""
        console.print("\n📊 [bold yellow]Step 3: Evaluating Transcript[/bold yellow]")
        self._print_timestamp("Starting transcript evaluation...")

        # In dry-run mode, skip transcript existence check
        if not self.config.dry_run:
            # Check if transcript was generated
            if not transcript_path.exists():
                console.print(f"❌ [red]Transcript not found: {transcript_path}[/red]")
                console.print("   The test case execution may have failed.")
                return False

        # Determine agent directory and construct paths to tool definitions and instructions
        agent_dir = (
            transcript_path.parent.parent
        )  # Go up from test_cases/ to agent root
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

        # Convert paths to relative for cleaner prompts
        rel_transcript_path = transcript_path.relative_to(self.config.project_root)
        rel_instruction_txt_path = instruction_txt_path.relative_to(
            self.config.project_root
        )

        # Create tool definitions reference string
        if len(tool_definition_files) == 1:
            tool_def_text = f"@{tool_definition_files[0]}"
        else:
            tool_def_text = " and ".join(f"@{f}" for f in tool_definition_files)

        # Build prompt text
        prompt_text = f"eval @{rel_transcript_path} using @{self.config.transcript_eval_rule}. Tool definitions are in {tool_def_text} and instructions are in @{rel_instruction_txt_path}"

        # Build Claude evaluation command with tool definitions and instructions context
        claude_cmd = [self.config.claude_cli_path, "-p", prompt_text]

        if self.config.claude_skip_permissions:
            claude_cmd.append("--dangerously-skip-permissions")

        # Print the actual prompt being sent to Claude
        console.print("[bold cyan]Claude Prompt:[/bold cyan]")
        console.print(Panel(prompt_text, title="Prompt", border_style="cyan"))

        if self.config.verbose:
            console.print(f"[dim]Command: {' '.join(claude_cmd)}[/dim]")

        if self.config.dry_run:
            console.print(
                "[yellow]Dry run: Would execute Claude evaluation command[/yellow]"
            )
            return True

        return self._execute_command(claude_cmd, "Transcript evaluation")

    def _validate_evaluation_json(self, evaluation_json_path: Path) -> bool:
        """Validate that evaluation.json was created and has the correct format."""
        console.print(
            "\n🔍 [bold yellow]Step 4: Validating Evaluation JSON[/bold yellow]"
        )
        self._print_timestamp("Starting evaluation JSON validation...")

        if self.config.dry_run:
            console.print(
                "[yellow]Dry run: Would validate evaluation.json format[/yellow]"
            )
            return True

        # Check if file exists
        if not evaluation_json_path.exists():
            console.print(
                f"❌ [red]Evaluation JSON not found: {evaluation_json_path}[/red]"
            )
            console.print(
                "   The transcript evaluation may have failed to generate the JSON file."
            )
            return False

        # Expected fields and their types
        expected_fields = {
            "answer_match": bool,
            "fair_chance": bool,
            "expected_tool_calls": int,
            "actual_tool_calls": int,
            "all_tools_were_called": bool,
        }

        try:
            # Load and validate JSON
            with open(evaluation_json_path, "r", encoding="utf-8") as f:
                evaluation_data = json.load(f)

            # Check if it's a dictionary
            if not isinstance(evaluation_data, dict):
                console.print(
                    f"❌ [red]Evaluation JSON should be an object, got {type(evaluation_data).__name__}[/red]"
                )
                return False

            # Check for required fields and their types
            missing_fields = []
            invalid_types = []

            for field_name, expected_type in expected_fields.items():
                if field_name not in evaluation_data:
                    missing_fields.append(field_name)
                else:
                    value = evaluation_data[field_name]
                    if not isinstance(value, expected_type):
                        invalid_types.append(
                            f"{field_name} (expected {expected_type.__name__}, got {type(value).__name__})"
                        )

            # Report validation results
            if missing_fields or invalid_types:
                console.print("❌ [red]Evaluation JSON format validation failed[/red]")
                if missing_fields:
                    console.print(f"   Missing fields: {', '.join(missing_fields)}")
                if invalid_types:
                    console.print(f"   Invalid types: {', '.join(invalid_types)}")

                console.print("\n[yellow]Expected format:[/yellow]")
                console.print(
                    Panel(
                        json.dumps(expected_fields, indent=2),
                        title="Expected Structure",
                        border_style="yellow",
                    )
                )

                return False

            console.print("✅ [green]Evaluation JSON format validation passed[/green]")

            # Show summary of evaluation results
            console.print("[dim]Evaluation summary:[/dim]")
            console.print(
                f"[dim]  • Answer match: {evaluation_data['answer_match']}[/dim]"
            )
            console.print(
                f"[dim]  • Fair chance: {evaluation_data['fair_chance']}[/dim]"
            )
            console.print(
                f"[dim]  • Tool calls: {evaluation_data['actual_tool_calls']}/{evaluation_data['expected_tool_calls']}[/dim]"
            )
            console.print(
                f"[dim]  • All tools called: {evaluation_data['all_tools_were_called']}[/dim]"
            )

            return True

        except json.JSONDecodeError as e:
            console.print(f"❌ [red]Invalid JSON format: {e}[/red]")
            return False
        except Exception as e:
            console.print(f"❌ [red]Error validating evaluation JSON: {e}[/red]")
            return False

    def _create_workflow_status_json(
        self, workflow_json_path: Path, workflow_status: dict
    ) -> bool:
        """Create the workflow status JSON file."""
        console.print(
            "\n📋 [bold yellow]Step 5: Creating Workflow Status JSON[/bold yellow]"
        )
        self._print_timestamp("Creating workflow status JSON...")

        if self.config.dry_run:
            console.print("[yellow]Dry run: Would create workflow status JSON[/yellow]")
            return True

        try:
            with open(workflow_json_path, "w", encoding="utf-8") as f:
                json.dump(workflow_status, f, indent=2)

            console.print(
                f"✅ [green]Workflow status JSON created: {workflow_json_path.name}[/green]"
            )

            # Show status summary
            console.print("[dim]Workflow status:[/dim]")
            for step, completed in workflow_status.items():
                status_icon = "✅" if completed else "❌"
                console.print(f"[dim]  {status_icon} {step}: {completed}[/dim]")

            return True

        except Exception as e:
            console.print(f"❌ [red]Error creating workflow status JSON: {e}[/red]")
            return False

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
