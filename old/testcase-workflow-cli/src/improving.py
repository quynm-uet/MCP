"""Test Case Improvement System based on evaluation results."""

import subprocess
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .config import Config
from .stats import EvaluationData, TestCaseEvaluationAnalyzer

console = Console(force_terminal=True)


class ImprovementRequest(BaseModel):
    """Request for improvement based on evaluation data."""

    test_case_id: str
    evaluation_data: EvaluationData
    evaluation_report_path: Optional[Path] = None
    improvement_type: str  # "instruction", "tools_description", "testcase"
    priority: str  # "critical", "important", "enhancement"
    reason: str


class TestCaseImprover:
    """Analyzes test case evaluation results and improves agent components using Claude."""

    def __init__(self, config: Config, verbose: bool = False):
        self.config = config
        self.verbose = verbose
        self.analyzer = TestCaseEvaluationAnalyzer(verbose=verbose)

    def scan_and_improve(
        self,
        agent_dir: Path,
        improve_instruction: bool = False,
        improve_tools_description: bool = False,
        improve_testcase: bool = False,
        test_case_numbers: Optional[List[str]] = None,
    ) -> bool:
        """
        Scan agent directory for evaluation results and perform improvements.

        Args:
            agent_dir: Path to agent directory
            improve_instruction: Whether to improve agent instructions
            improve_tools_description: Whether to improve tool descriptions
            improve_testcase: Whether to improve test cases
            test_case_numbers: Optional list of specific test case numbers to process

        Returns:
            True if scan and improvements completed successfully
        """
        if not any([improve_instruction, improve_tools_description, improve_testcase]):
            console.print("❌ [red]No improvement types specified[/red]")
            return False

        console.print(
            f"\n🔍 [bold blue]Scanning agent directory: {agent_dir}[/bold blue]"
        )

        # Scan for evaluation data
        if not self.analyzer.scan_agent_directory(agent_dir):
            return False

        if not self.analyzer.results:
            console.print("📊 [yellow]No evaluation data found to analyze[/yellow]")
            return True

        # Filter by specific test case numbers if provided
        if test_case_numbers:
            filtered_results = []
            for result in self.analyzer.results:
                if result.test_case_id in test_case_numbers:
                    filtered_results.append(result)

            if not filtered_results:
                console.print(
                    f"⚠️  [yellow]No evaluation data found for specified test cases: {test_case_numbers}[/yellow]"
                )
                return True

            self.analyzer.results = filtered_results
            console.print(
                f"🎯 [blue]Filtered to {len(filtered_results)} test cases[/blue]"
            )

        # Analyze and generate improvement requests
        improvement_requests = self._analyze_evaluation_results()

        if not improvement_requests:
            console.print(
                "✅ [green]No improvements needed based on evaluation results[/green]"
            )
            return True

        # Group improvement requests by type
        instruction_requests = [
            r
            for r in improvement_requests
            if r.improvement_type == "instruction" and improve_instruction
        ]
        tools_requests = [
            r
            for r in improvement_requests
            if r.improvement_type == "tools_description" and improve_tools_description
        ]
        testcase_requests = [
            r
            for r in improvement_requests
            if r.improvement_type == "testcase" and improve_testcase
        ]

        # Display improvement plan
        self._display_improvement_plan(
            instruction_requests, tools_requests, testcase_requests
        )

        # Execute improvements
        success = True

        if instruction_requests:
            success &= self._improve_agent_instructions(agent_dir, instruction_requests)

        if tools_requests:
            success &= self._improve_tools_descriptions(agent_dir, tools_requests)

        if testcase_requests:
            success &= self._improve_test_cases(agent_dir, testcase_requests)

        return success

    def _analyze_evaluation_results(self) -> List[ImprovementRequest]:
        """Analyze evaluation results and generate improvement requests."""
        improvement_requests = []

        for result in self.analyzer.results:
            data = result.evaluation_data
            test_case_id = result.test_case_id

            # Find corresponding evaluation report
            evaluation_report_path = (
                result.evaluation_path.parent / f"{test_case_id}-evaluation-report.md"
            )
            if not evaluation_report_path.exists():
                evaluation_report_path = None

            improvement_requests.append(
                ImprovementRequest(
                    test_case_id=test_case_id,
                    evaluation_data=data,
                    evaluation_report_path=evaluation_report_path,
                    improvement_type="testcase",
                    priority="critical",
                    reason="Tool responses in test case are incorrect",
                )
            )

            # Only check fair_chance_detailed for specific improvements
            if data.fair_chance_detailed:
                detailed = data.fair_chance_detailed

                # Instructions improvement: only if clear_instruction or complete_instruction is false
                if not detailed.clear_instruction or not detailed.complete_instruction:
                    improvement_requests.append(
                        ImprovementRequest(
                            test_case_id=test_case_id,
                            evaluation_data=data,
                            evaluation_report_path=evaluation_report_path,
                            improvement_type="instruction",
                            priority="critical",
                            reason="Agent instructions are unclear or incomplete",
                        )
                    )

                # Tools improvement: only if clear_tool_description or complete_tool_description is false
                if (
                    not detailed.clear_tool_description
                    or not detailed.complete_tool_description
                ):
                    improvement_requests.append(
                        ImprovementRequest(
                            test_case_id=test_case_id,
                            evaluation_data=data,
                            evaluation_report_path=evaluation_report_path,
                            improvement_type="tools_description",
                            priority="critical",
                            reason="Tool descriptions are unclear or incomplete",
                        )
                    )
            elif not data.fair_chance:
                # If no detailed data but fair_chance is false, assume all types need improvement
                improvement_requests.extend(
                    [
                        ImprovementRequest(
                            test_case_id=test_case_id,
                            evaluation_data=data,
                            evaluation_report_path=evaluation_report_path,
                            improvement_type="instruction",
                            priority="critical",
                            reason="Agent did not have fair chance - instructions may be unclear",
                        ),
                        ImprovementRequest(
                            test_case_id=test_case_id,
                            evaluation_data=data,
                            evaluation_report_path=evaluation_report_path,
                            improvement_type="tools_description",
                            priority="critical",
                            reason="Agent did not have fair chance - tool descriptions may be unclear",
                        ),
                    ]
                )

            # Important issues (P2) - only if fair_chance is true but other issues exist
            if data.fair_chance and not data.answer_match:
                improvement_requests.append(
                    ImprovementRequest(
                        test_case_id=test_case_id,
                        evaluation_data=data,
                        evaluation_report_path=evaluation_report_path,
                        improvement_type="instruction",
                        priority="important",
                        reason="Agent response does not match expected answer",
                    )
                )

            elif data.fair_chance and not data.all_tools_were_called:
                improvement_requests.append(
                    ImprovementRequest(
                        test_case_id=test_case_id,
                        evaluation_data=data,
                        evaluation_report_path=evaluation_report_path,
                        improvement_type="instruction",
                        priority="important",
                        reason="Agent did not use all required tools",
                    )
                )

            # Enhancement issues (P3) - only if fair_chance is true and answer matches
            elif (
                data.fair_chance
                and data.answer_match
                and data.expected_tool_calls != data.actual_tool_calls
            ):
                improvement_requests.append(
                    ImprovementRequest(
                        test_case_id=test_case_id,
                        evaluation_data=data,
                        evaluation_report_path=evaluation_report_path,
                        improvement_type="instruction",
                        priority="enhancement",
                        reason="Agent tool call count does not match expected",
                    )
                )

        return improvement_requests

    def _display_improvement_plan(
        self,
        instruction_requests: List[ImprovementRequest],
        tools_requests: List[ImprovementRequest],
        testcase_requests: List[ImprovementRequest],
    ) -> None:
        """Display the improvement plan in a formatted table."""
        if not any([instruction_requests, tools_requests, testcase_requests]):
            return

        console.print("\n📋 [bold cyan]Improvement Plan[/bold cyan]")

        # Create summary table
        table = Table(title="Improvements to Execute")
        table.add_column("Type", style="cyan", no_wrap=True)
        table.add_column("Critical", justify="center", style="red")
        table.add_column("Important", justify="center", style="yellow")
        table.add_column("Enhancement", justify="center", style="green")
        table.add_column("Total", justify="center", style="bold")

        for improvement_type, requests in [
            ("Instructions", instruction_requests),
            ("Tool Descriptions", tools_requests),
            ("Test Cases", testcase_requests),
        ]:
            if not requests:
                continue

            critical = len([r for r in requests if r.priority == "critical"])
            important = len([r for r in requests if r.priority == "important"])
            enhancement = len([r for r in requests if r.priority == "enhancement"])
            total = len(requests)

            table.add_row(
                improvement_type,
                str(critical) if critical > 0 else "-",
                str(important) if important > 0 else "-",
                str(enhancement) if enhancement > 0 else "-",
                str(total),
            )

        console.print(table)

        # Display detailed list
        for improvement_type, requests in [
            ("🔧 Agent Instructions", instruction_requests),
            ("🛠️  Tool Descriptions", tools_requests),
            ("📝 Test Cases", testcase_requests),
        ]:
            if not requests:
                continue

            console.print(f"\n{improvement_type}:")
            for request in sorted(requests, key=lambda x: (x.priority, x.test_case_id)):
                priority_color = {
                    "critical": "red",
                    "important": "yellow",
                    "enhancement": "green",
                }.get(request.priority, "white")

                console.print(
                    f"  • [bold {priority_color}]{request.priority.upper()}[/bold {priority_color}] "
                    f"{request.test_case_id}: {request.reason}"
                )

    def _collect_evaluation_reports(
        self, requests: List[ImprovementRequest]
    ) -> List[Path]:
        """Collect unique evaluation report paths from improvement requests."""
        report_paths = []
        seen_paths = set()

        for request in requests:
            if (
                request.evaluation_report_path
                and request.evaluation_report_path.exists()
            ):
                if request.evaluation_report_path not in seen_paths:
                    report_paths.append(request.evaluation_report_path)
                    seen_paths.add(request.evaluation_report_path)

        return report_paths

    def _improve_agent_instructions(
        self, agent_dir: Path, requests: List[ImprovementRequest]
    ) -> bool:
        """Improve agent instructions using Claude with workflow-style approach."""
        console.print("\n🔧 [bold yellow]Improving Agent Instructions[/bold yellow]")

        # Find instruction file
        instruction_file = agent_dir / "instruction.txt"
        if not instruction_file.exists():
            console.print(
                f"❌ [red]Instruction file not found: {instruction_file}[/red]"
            )
            return False

        # Use the same approach as workflow.py for instruction improvement
        return self._improve_single_file_workflow_style(
            target_file=instruction_file,
            agent_dir=agent_dir,
            requests=requests,
            improvement_rule=self.config.agent_instruction_improvement_rule,
            improvement_type="agent instructions",
        )

    def _improve_tools_descriptions(
        self, agent_dir: Path, requests: List[ImprovementRequest]
    ) -> bool:
        """Improve tool descriptions using Claude with workflow-style approach."""
        console.print("\n🛠️  [bold yellow]Improving Tool Descriptions[/bold yellow]")

        # Find tool definition files
        app_file = agent_dir / "src" / "app.py"
        main_part1_file = agent_dir / "src" / "main_part1.py"
        main_part2_file = agent_dir / "src" / "main_part2.py"

        # Determine which tool definition files exist and use them
        tool_definition_files = []
        if app_file.exists():
            tool_definition_files.append(app_file)
        else:
            # Check for main_part1.py and main_part2.py
            if main_part1_file.exists():
                tool_definition_files.append(main_part1_file)
            if main_part2_file.exists():
                tool_definition_files.append(main_part2_file)

            # If neither app.py nor main_part files exist, exit with error
            if not tool_definition_files:
                console.print(
                    f"❌ [red]No tool definition files found in {agent_dir / 'src'}[/red]"
                )
                console.print(
                    "   Expected one of: app.py, main_part1.py, main_part2.py"
                )
                return False

        # Use the same approach as workflow.py for tools improvement
        success = True
        for tool_file in tool_definition_files:
            file_success = self._improve_single_file_workflow_style(
                target_file=tool_file,
                agent_dir=agent_dir,
                requests=requests,
                improvement_rule=self.config.tools_description_improvement_rule,
                improvement_type=f"tool descriptions in {tool_file.name}",
            )
            success &= file_success

        return success

    def _improve_test_cases(
        self, agent_dir: Path, requests: List[ImprovementRequest]
    ) -> bool:
        """Improve test cases using Claude with the same approach as workflow.py."""
        console.print("\n📝 [bold yellow]Improving Test Cases[/bold yellow]")

        success = True

        # Group requests by test case
        test_case_requests = {}
        for request in requests:
            if request.test_case_id not in test_case_requests:
                test_case_requests[request.test_case_id] = []
            test_case_requests[request.test_case_id].append(request)

        # Improve each test case using the same approach as workflow.py
        for test_case_id, case_requests in test_case_requests.items():
            test_case_file = agent_dir / "test_cases" / f"{test_case_id}.json"
            if not test_case_file.exists():
                console.print(
                    f"❌ [red]Test case file not found: {test_case_file}[/red]"
                )
                success = False
                continue

            console.print(f"🔧 [blue]Improving test case: {test_case_id}[/blue]")

            # Use the same approach as workflow.py _step1_improve_testcase
            case_success = self._improve_single_testcase_workflow_style(
                test_case_file, agent_dir, case_requests
            )
            success &= case_success

        return success

    def _improve_single_file_workflow_style(
        self,
        target_file: Path,
        agent_dir: Path,
        requests: List[ImprovementRequest],
        improvement_rule: str,
        improvement_type: str,
    ) -> bool:
        """Improve a single file using the same approach as workflow.py."""
        if self.config.dry_run:
            console.print(
                f"[yellow]Dry run: Would improve {improvement_type} in {target_file.name}[/yellow]"
            )
            return True

        try:
            # Construct paths to tool definitions and instructions (same as workflow.py)
            app_py_path = agent_dir / "src" / "app.py"
            main_part1_path = agent_dir / "src" / "main_part1.py"
            main_part2_path = agent_dir / "src" / "main_part2.py"
            instruction_txt_path = agent_dir / "instruction.txt"

            # Determine which tool definition files exist
            tool_definition_files = []
            if app_py_path.exists():
                tool_definition_files.append(
                    app_py_path.relative_to(self.config.project_root)
                )
            else:
                if main_part1_path.exists():
                    tool_definition_files.append(
                        main_part1_path.relative_to(self.config.project_root)
                    )
                if main_part2_path.exists():
                    tool_definition_files.append(
                        main_part2_path.relative_to(self.config.project_root)
                    )

            # Convert paths to relative for cleaner prompts
            rel_target_path = target_file.relative_to(self.config.project_root)
            rel_instruction_txt_path = instruction_txt_path.relative_to(
                self.config.project_root
            )

            # Collect evaluation reports for these requests
            evaluation_reports = self._collect_evaluation_reports(requests)

            # Create tool definitions reference string
            if len(tool_definition_files) == 1:
                tool_def_text = f"@{tool_definition_files[0]}"
            elif len(tool_definition_files) > 1:
                tool_def_text = " and ".join(f"@{f}" for f in tool_definition_files)
            else:
                # Fallback to app.py reference for backward compatibility
                rel_app_py_path = app_py_path.relative_to(self.config.project_root)
                tool_def_text = f"@{rel_app_py_path}"

            # Build prompt text (same pattern as workflow.py)
            prompt_text = f"improve @{rel_target_path} using @{improvement_rule}. Tool definitions are in {tool_def_text} and instructions are in @{rel_instruction_txt_path}"

            # Add evaluation reports to the prompt if available
            if evaluation_reports:
                rel_report_paths = []
                for report_path in evaluation_reports:
                    rel_report_path = report_path.relative_to(self.config.project_root)
                    rel_report_paths.append(f"@{rel_report_path}")

                prompt_text += (
                    f" and review the evaluation reports: {' '.join(rel_report_paths)}"
                )

            prompt_text += ". Write the improved version in the same file. Create a file with the same name but with suffix _improvements.txt with description of the improvements."

            # Build Claude command with tool definitions and instructions context
            claude_cmd = [self.config.claude_cli_path, "-p", '"' + prompt_text + '"']

            if self.config.claude_skip_permissions:
                claude_cmd.insert(1, "--dangerously-skip-permissions")

            # Print the actual prompt being sent to Claude
            console.print("[bold cyan]Claude Prompt:[/bold cyan]")
            console.print(Panel(prompt_text, title="Prompt", border_style="cyan"))

            # Show evaluation reports being included
            if evaluation_reports:
                console.print(
                    f"[dim]Including {len(evaluation_reports)} evaluation report(s) for context[/dim]"
                )

            if self.verbose:
                console.print(f"[dim]Command: {' '.join(claude_cmd)}[/dim]")

            # Execute Claude CLI
            result = subprocess.run(
                claude_cmd,
                capture_output=not self.verbose,
                text=True,
                cwd=self.config.project_root,
                timeout=600,  # 10 minute timeout
            )

            if result.returncode == 0:
                console.print(
                    f"✅ [green]Successfully improved {improvement_type}[/green]"
                )
                return True
            else:
                console.print(f"❌ [red]Failed to improve {improvement_type}[/red]")
                if result.stderr:
                    console.print(f"[red]Error: {result.stderr}[/red]")
                return False

        except subprocess.TimeoutExpired:
            console.print(f"❌ [red]Claude CLI timed out for {improvement_type}[/red]")
            return False
        except Exception as e:
            console.print(f"❌ [red]Error improving {improvement_type}: {e}[/red]")
            return False

    def _improve_single_testcase_workflow_style(
        self, testcase_path: Path, agent_dir: Path, requests: List[ImprovementRequest]
    ) -> bool:
        """Improve a single test case using the same approach as workflow.py."""
        if self.config.dry_run:
            console.print(
                f"[yellow]Dry run: Would improve test case {testcase_path.name}[/yellow]"
            )
            return True

        try:
            # Construct paths to tool definitions and instructions (same as workflow.py)
            app_py_path = agent_dir / "src" / "app.py"
            main_part1_path = agent_dir / "src" / "main_part1.py"
            main_part2_path = agent_dir / "src" / "main_part2.py"
            instruction_txt_path = agent_dir / "instruction.txt"

            # Determine which tool definition files exist
            tool_definition_files = []
            if app_py_path.exists():
                tool_definition_files.append(
                    app_py_path.relative_to(self.config.project_root)
                )
            else:
                if main_part1_path.exists():
                    tool_definition_files.append(
                        main_part1_path.relative_to(self.config.project_root)
                    )
                if main_part2_path.exists():
                    tool_definition_files.append(
                        main_part2_path.relative_to(self.config.project_root)
                    )

            # Convert paths to relative for cleaner prompts
            rel_testcase_path = testcase_path.relative_to(self.config.project_root)
            rel_instruction_txt_path = instruction_txt_path.relative_to(
                self.config.project_root
            )

            # Collect evaluation reports for these requests
            evaluation_reports = self._collect_evaluation_reports(requests)

            # Create tool definitions reference string
            if len(tool_definition_files) == 1:
                tool_def_text = f"@{tool_definition_files[0]}"
            elif len(tool_definition_files) > 1:
                tool_def_text = " and ".join(f"@{f}" for f in tool_definition_files)
            else:
                # Fallback to app.py reference for backward compatibility
                rel_app_py_path = app_py_path.relative_to(self.config.project_root)
                tool_def_text = f"@{rel_app_py_path}"

            # Build prompt text (same pattern as workflow.py)
            prompt_text = f"improve @{rel_testcase_path} using @{self.config.testcase_improvement_rule}. Tool definitions are in {tool_def_text} and instructions are in @{rel_instruction_txt_path}"

            # Add evaluation reports to the prompt if available
            if evaluation_reports:
                rel_report_paths = []
                for report_path in evaluation_reports:
                    rel_report_path = report_path.relative_to(self.config.project_root)
                    rel_report_paths.append(f"@{rel_report_path}")

                prompt_text += (
                    f" and review the evaluation reports: {' '.join(rel_report_paths)}"
                )

            prompt_text += ". Write the improved version in the same file. Create a file with the same name but with suffix _improvements.txt with description of the improvements."

            # Build Claude command with tool definitions and instructions context
            claude_cmd = [self.config.claude_cli_path, "-p", '"' + prompt_text + '"']

            if self.config.claude_skip_permissions:
                claude_cmd.insert(1, "--dangerously-skip-permissions")

            # Print the actual prompt being sent to Claude
            console.print("[bold cyan]Claude Prompt:[/bold cyan]")
            console.print(Panel(prompt_text, title="Prompt", border_style="cyan"))

            # Show evaluation reports being included
            if evaluation_reports:
                console.print(
                    f"[dim]Including {len(evaluation_reports)} evaluation report(s) for context[/dim]"
                )

            if self.verbose:
                console.print(f"[dim]Command: {' '.join(claude_cmd)}[/dim]")

            # Execute Claude CLI
            result = subprocess.run(
                claude_cmd,
                capture_output=not self.verbose,
                text=True,
                cwd=self.config.project_root,
                timeout=600,  # 10 minute timeout
            )

            if result.returncode == 0:
                console.print(
                    f"✅ [green]Successfully improved test case {testcase_path.name}[/green]"
                )
                return True
            else:
                console.print(
                    f"❌ [red]Failed to improve test case {testcase_path.name}[/red]"
                )
                if result.stderr:
                    console.print(f"[red]Error: {result.stderr}[/red]")
                return False

        except subprocess.TimeoutExpired:
            console.print(
                f"❌ [red]Claude CLI timed out for test case {testcase_path.name}[/red]"
            )
            return False
        except Exception as e:
            console.print(
                f"❌ [red]Error improving test case {testcase_path.name}: {e}[/red]"
            )
            return False
