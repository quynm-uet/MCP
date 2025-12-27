"""Test Case Evaluation Statistics Analysis."""

import json
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel, ValidationError
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console(force_terminal=True)


class FairChanceDetailed(BaseModel):
    clear_instruction: bool
    complete_instruction: bool
    clear_tool_description: bool
    complete_tool_description: bool
    correct_tools_response: bool


class EvaluationData(BaseModel):
    """Pydantic model for evaluation JSON data validation."""

    answer_match: bool
    fair_chance: bool
    expected_tool_calls: int
    actual_tool_calls: int
    all_tools_were_called: bool
    fair_chance_detailed: Optional[FairChanceDetailed] = None


class FeasibilityDetailed(BaseModel):
    clear_instruction: bool
    complete_instruction: bool
    clear_tool_description: bool
    complete_tool_description: bool
    tool_coverage: bool
    parameter_derivability: bool
    workflow_coherence: bool
    response_generation_feasible: Optional[bool] = None


class FeasibilityData(BaseModel):
    """Pydantic model for feasibility JSON data validation."""

    test_case_id: str
    feasibility_status: str  # "feasible|questionable|infeasible"
    feasibility_score: float  # 0.0-1.0
    feasibility_detailed: FeasibilityDetailed
    expected_tool_calls: int
    available_tools: int
    missing_tools: List[str]
    response_generation_gaps: Optional[List[str]] = None


class TestCaseEvaluationResult(BaseModel):
    """Combined test case and evaluation data."""

    test_case_id: str
    evaluation_path: Path
    evaluation_data: EvaluationData


class TestCaseFeasibilityResult(BaseModel):
    """Combined test case and feasibility data."""

    test_case_id: str
    feasibility_path: Path
    feasibility_data: FeasibilityData


class EvaluationStats(BaseModel):
    """Statistics calculated from evaluation data."""

    total_cases: int
    answer_match_count: int
    answer_match_rate: float
    fair_chance_count: int
    fair_chance_rate: float
    all_tools_called_count: int
    all_tools_called_rate: float
    perfect_match_count: int  # answer_match AND fair_chance AND all_tools_called
    perfect_match_rate: float
    tool_call_accuracy_sum: int
    tool_call_accuracy_count: int
    avg_expected_tool_calls: float
    avg_actual_tool_calls: float
    tool_call_match_count: int  # expected == actual
    tool_call_match_rate: float

    # Fair chance detailed statistics (when available)
    fair_chance_detailed_available: int  # Count of cases with detailed data
    clear_instruction_count: int
    clear_instruction_rate: float
    complete_instruction_count: int
    complete_instruction_rate: float
    clear_tool_description_count: int
    clear_tool_description_rate: float
    complete_tool_description_count: int
    complete_tool_description_rate: float
    correct_tools_response_count: int
    correct_tools_response_rate: float


class TestCaseEvaluationAnalyzer:
    """Analyzes test case evaluation data and generates statistics."""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.results: List[TestCaseEvaluationResult] = []
        self.feasibility_results: List[TestCaseFeasibilityResult] = []

    def scan_agent_directory(self, agent_dir: Path) -> bool:
        """
        Scan agent directory for evaluation and feasibility JSON files.

        Args:
            agent_dir: Path to agent directory

        Returns:
            True if scan completed successfully, False otherwise
        """
        if not agent_dir.exists():
            console.print(f"❌ [red]Agent directory does not exist: {agent_dir}[/red]")
            return False

        if not agent_dir.is_dir():
            console.print(f"❌ [red]Path is not a directory: {agent_dir}[/red]")
            return False

        test_cases_dir = agent_dir / "test_cases"
        if not test_cases_dir.exists():
            console.print(
                f"❌ [red]Test cases directory does not exist: {test_cases_dir}[/red]"
            )
            return False

        # Find all evaluation JSON files
        evaluation_pattern = "TC-*-evaluation.json"
        evaluation_files = list(test_cases_dir.glob(evaluation_pattern))

        if not evaluation_files:
            console.print(
                f"⚠️  [yellow]No evaluation files found in {test_cases_dir}[/yellow]"
            )
            console.print(f"   Looking for pattern: {evaluation_pattern}")
        else:
            if self.verbose:
                console.print(f"🔍 Found {len(evaluation_files)} evaluation files")

            # Process each evaluation file
            for eval_path in sorted(evaluation_files):
                self._process_evaluation_file(eval_path)

        # Find all feasibility JSON files
        feasibility_pattern = "TC-*-feasibility.json"
        feasibility_files = list(test_cases_dir.glob(feasibility_pattern))

        if feasibility_files:
            if self.verbose:
                console.print(f"🔍 Found {len(feasibility_files)} feasibility files")

            # Process each feasibility file
            for feasibility_path in sorted(feasibility_files):
                self._process_feasibility_file(feasibility_path)

        return True

    def _process_evaluation_file(self, eval_path: Path) -> None:
        """Process a single evaluation JSON file."""
        # Extract test case ID from filename (e.g., "TC-067" from "TC-067-evaluation.json")
        test_case_id = eval_path.stem.replace("-evaluation", "")

        try:
            # Read and parse JSON
            with open(eval_path, "r") as f:
                raw_data = json.load(f)

            # Validate with Pydantic
            evaluation_data = EvaluationData(**raw_data)

            # Create result
            result = TestCaseEvaluationResult(
                test_case_id=test_case_id,
                evaluation_path=eval_path,
                evaluation_data=evaluation_data,
            )

            self.results.append(result)

            if self.verbose:
                console.print(f"✅ Processed: {test_case_id}")

        except json.JSONDecodeError as e:
            console.print(f"❌ [red]Invalid JSON in {eval_path}: {e}[/red]")
        except ValidationError as e:
            console.print(f"❌ [red]Invalid evaluation data in {eval_path}:[/red]")
            for error in e.errors():
                console.print(f"   • {error['loc'][0]}: {error['msg']}")
        except Exception as e:
            console.print(f"❌ [red]Error processing {eval_path}: {e}[/red]")

    def _process_feasibility_file(self, feasibility_path: Path) -> None:
        """Process a single feasibility JSON file."""
        # Extract test case ID from filename (e.g., "TC-067" from "TC-067-feasibility.json")
        test_case_id = feasibility_path.stem.replace("-feasibility", "")

        try:
            # Read and parse JSON
            with open(feasibility_path, "r") as f:
                raw_data = json.load(f)

            # Validate with Pydantic
            feasibility_data = FeasibilityData(**raw_data)

            # Create result
            result = TestCaseFeasibilityResult(
                test_case_id=test_case_id,
                feasibility_path=feasibility_path,
                feasibility_data=feasibility_data,
            )

            self.feasibility_results.append(result)

            if self.verbose:
                console.print(f"✅ Processed feasibility: {test_case_id}")

        except json.JSONDecodeError as e:
            console.print(f"❌ [red]Invalid JSON in {feasibility_path}: {e}[/red]")
        except ValidationError as e:
            console.print(
                f"❌ [red]Invalid feasibility data in {feasibility_path}:[/red]"
            )
            for error in e.errors():
                console.print(f"   • {error['loc'][0]}: {error['msg']}")
        except Exception as e:
            console.print(f"❌ [red]Error processing {feasibility_path}: {e}[/red]")

    def calculate_statistics(self) -> EvaluationStats:
        """Calculate comprehensive statistics from evaluation results."""
        if not self.results:
            return EvaluationStats(
                total_cases=0,
                answer_match_count=0,
                answer_match_rate=0.0,
                fair_chance_count=0,
                fair_chance_rate=0.0,
                all_tools_called_count=0,
                all_tools_called_rate=0.0,
                perfect_match_count=0,
                perfect_match_rate=0.0,
                tool_call_accuracy_sum=0,
                tool_call_accuracy_count=0,
                avg_expected_tool_calls=0.0,
                avg_actual_tool_calls=0.0,
                tool_call_match_count=0,
                tool_call_match_rate=0.0,
                fair_chance_detailed_available=0,
                clear_instruction_count=0,
                clear_instruction_rate=0.0,
                complete_instruction_count=0,
                complete_instruction_rate=0.0,
                clear_tool_description_count=0,
                clear_tool_description_rate=0.0,
                complete_tool_description_count=0,
                complete_tool_description_rate=0.0,
                correct_tools_response_count=0,
                correct_tools_response_rate=0.0,
            )

        total = len(self.results)
        answer_match_count = sum(
            1 for r in self.results if r.evaluation_data.answer_match
        )
        fair_chance_count = sum(
            1 for r in self.results if r.evaluation_data.fair_chance
        )
        all_tools_called_count = sum(
            1 for r in self.results if r.evaluation_data.all_tools_were_called
        )

        # Perfect match: all three boolean fields are True
        perfect_match_count = sum(
            1
            for r in self.results
            if (
                r.evaluation_data.answer_match
                and r.evaluation_data.fair_chance
                and r.evaluation_data.all_tools_were_called
            )
        )

        # Tool call statistics
        expected_sum = sum(r.evaluation_data.expected_tool_calls for r in self.results)
        actual_sum = sum(r.evaluation_data.actual_tool_calls for r in self.results)
        tool_call_match_count = sum(
            1
            for r in self.results
            if r.evaluation_data.expected_tool_calls
            == r.evaluation_data.actual_tool_calls
        )

        # Fair chance detailed statistics
        fair_chance_detailed_available = sum(
            1
            for r in self.results
            if r.evaluation_data.fair_chance_detailed is not None
        )
        clear_instruction_count = sum(
            1
            for r in self.results
            if r.evaluation_data.fair_chance_detailed is not None
            and r.evaluation_data.fair_chance_detailed.clear_instruction
        )
        complete_instruction_count = sum(
            1
            for r in self.results
            if r.evaluation_data.fair_chance_detailed is not None
            and r.evaluation_data.fair_chance_detailed.complete_instruction
        )
        clear_tool_description_count = sum(
            1
            for r in self.results
            if r.evaluation_data.fair_chance_detailed is not None
            and r.evaluation_data.fair_chance_detailed.clear_tool_description
        )
        complete_tool_description_count = sum(
            1
            for r in self.results
            if r.evaluation_data.fair_chance_detailed is not None
            and r.evaluation_data.fair_chance_detailed.complete_tool_description
        )
        correct_tools_response_count = sum(
            1
            for r in self.results
            if r.evaluation_data.fair_chance_detailed is not None
            and r.evaluation_data.fair_chance_detailed.correct_tools_response
        )

        # Calculate rates based on available detailed data (not total cases)
        if fair_chance_detailed_available > 0:
            clear_instruction_rate = (
                clear_instruction_count / fair_chance_detailed_available * 100
            )
            complete_instruction_rate = (
                complete_instruction_count / fair_chance_detailed_available * 100
            )
            clear_tool_description_rate = (
                clear_tool_description_count / fair_chance_detailed_available * 100
            )
            complete_tool_description_rate = (
                complete_tool_description_count / fair_chance_detailed_available * 100
            )
            correct_tools_response_rate = (
                correct_tools_response_count / fair_chance_detailed_available * 100
            )
        else:
            clear_instruction_rate = 0.0
            complete_instruction_rate = 0.0
            clear_tool_description_rate = 0.0
            complete_tool_description_rate = 0.0
            correct_tools_response_rate = 0.0

        return EvaluationStats(
            total_cases=total,
            answer_match_count=answer_match_count,
            answer_match_rate=answer_match_count / total * 100,
            fair_chance_count=fair_chance_count,
            fair_chance_rate=fair_chance_count / total * 100,
            all_tools_called_count=all_tools_called_count,
            all_tools_called_rate=all_tools_called_count / total * 100,
            perfect_match_count=perfect_match_count,
            perfect_match_rate=perfect_match_count / total * 100,
            tool_call_accuracy_sum=0,  # Not applicable for this metric
            tool_call_accuracy_count=0,  # Not applicable for this metric
            avg_expected_tool_calls=expected_sum / total,
            avg_actual_tool_calls=actual_sum / total,
            tool_call_match_count=tool_call_match_count,
            tool_call_match_rate=tool_call_match_count / total * 100,
            fair_chance_detailed_available=fair_chance_detailed_available,
            clear_instruction_count=clear_instruction_count,
            clear_instruction_rate=clear_instruction_rate,
            complete_instruction_count=complete_instruction_count,
            complete_instruction_rate=complete_instruction_rate,
            clear_tool_description_count=clear_tool_description_count,
            clear_tool_description_rate=clear_tool_description_rate,
            complete_tool_description_count=complete_tool_description_count,
            complete_tool_description_rate=complete_tool_description_rate,
            correct_tools_response_count=correct_tools_response_count,
            correct_tools_response_rate=correct_tools_response_rate,
        )

    def display_results_table(self) -> None:
        """Display evaluation results in a formatted table."""
        if not self.results:
            console.print("📊 [yellow]No evaluation data to display[/yellow]")
            return

        # Create table
        table = Table(title="Test Case Evaluation Results")
        table.add_column("Test Case ID", style="cyan", no_wrap=True)
        table.add_column("Answer Match", justify="center", width=12)
        table.add_column("Fair Chance", justify="center", width=11)
        table.add_column("Expected Calls", justify="right", style="magenta", width=14)
        table.add_column("Actual Calls", justify="right", style="magenta", width=12)
        table.add_column("Tools OK", justify="center", width=8)
        table.add_column("Status", justify="center")

        # Add rows
        for result in sorted(self.results, key=lambda x: x.test_case_id):
            data = result.evaluation_data

            # Determine overall status
            if data.answer_match and data.fair_chance and data.all_tools_were_called:
                status = "[bold green]✅ Perfect[/bold green]"
            elif data.answer_match:
                status = "[green]✅ Good[/green]"
            elif data.fair_chance:
                status = "[yellow]⚠️  Fair[/yellow]"
            else:
                status = "[red]❌ Failed[/red]"

            # Format boolean values with colors
            answer_match_str = (
                "[green]✅[/green]" if data.answer_match else "[red]❌[/red]"
            )
            fair_chance_str = (
                "[green]✅[/green]" if data.fair_chance else "[red]❌[/red]"
            )
            all_tools_str = (
                "[green]✅[/green]" if data.all_tools_were_called else "[red]❌[/red]"
            )

            # Color code tool calls based on match
            expected_str = str(data.expected_tool_calls)
            actual_str = str(data.actual_tool_calls)
            if data.expected_tool_calls == data.actual_tool_calls:
                expected_str = f"[green]{expected_str}[/green]"
                actual_str = f"[green]{actual_str}[/green]"
            else:
                expected_str = f"[yellow]{expected_str}[/yellow]"
                actual_str = f"[red]{actual_str}[/red]"

            table.add_row(
                result.test_case_id,
                answer_match_str,
                fair_chance_str,
                expected_str,
                actual_str,
                all_tools_str,
                status,
            )

        console.print(table)

    def display_detailed_results_table(self) -> None:
        """Display evaluation results with fair_chance_detailed breakdown when available."""
        if not self.results:
            console.print("📊 [yellow]No evaluation data to display[/yellow]")
            return

        # Check if any results have detailed fair chance data
        has_detailed_data = any(
            r.evaluation_data.fair_chance_detailed is not None for r in self.results
        )

        if not has_detailed_data:
            self.display_results_table()  # Fall back to regular table
            return

        # Create detailed table
        table = Table(title="Test Case Evaluation Results (with Fair Chance Details)")
        table.add_column("Test Case ID", style="cyan", no_wrap=True)
        table.add_column("Answer Match", justify="center", width=12)
        table.add_column("Fair Chance", justify="center", width=11)
        table.add_column("Clear Instr", justify="center", width=10)
        table.add_column("Complete Instr", justify="center", width=13)
        table.add_column("Clear Tool", justify="center", width=10)
        table.add_column("Complete Tool", justify="center", width=13)
        table.add_column("Correct Resp", justify="center", width=12)
        table.add_column("Tools OK", justify="center", width=8)
        table.add_column("Status", justify="center")

        # Add rows
        for result in sorted(self.results, key=lambda x: x.test_case_id):
            data = result.evaluation_data

            # Determine overall status
            if data.answer_match and data.fair_chance and data.all_tools_were_called:
                status = "[bold green]✅ Perfect[/bold green]"
            elif data.answer_match:
                status = "[green]✅ Good[/green]"
            elif data.fair_chance:
                status = "[yellow]⚠️  Fair[/yellow]"
            else:
                status = "[red]❌ Failed[/red]"

            # Format boolean values with colors
            answer_match_str = (
                "[green]✅[/green]" if data.answer_match else "[red]❌[/red]"
            )
            fair_chance_str = (
                "[green]✅[/green]" if data.fair_chance else "[red]❌[/red]"
            )
            all_tools_str = (
                "[green]✅[/green]" if data.all_tools_were_called else "[red]❌[/red]"
            )

            # Format detailed fair chance data
            if data.fair_chance_detailed is not None:
                clear_instr_str = (
                    "[green]✅[/green]"
                    if data.fair_chance_detailed.clear_instruction
                    else "[red]❌[/red]"
                )
                complete_instr_str = (
                    "[green]✅[/green]"
                    if data.fair_chance_detailed.complete_instruction
                    else "[red]❌[/red]"
                )
                clear_tool_str = (
                    "[green]✅[/green]"
                    if data.fair_chance_detailed.clear_tool_description
                    else "[red]❌[/red]"
                )
                complete_tool_str = (
                    "[green]✅[/green]"
                    if data.fair_chance_detailed.complete_tool_description
                    else "[red]❌[/red]"
                )
                correct_resp_str = (
                    "[green]✅[/green]"
                    if data.fair_chance_detailed.correct_tools_response
                    else "[red]❌[/red]"
                )
            else:
                clear_instr_str = "[dim]N/A[/dim]"
                complete_instr_str = "[dim]N/A[/dim]"
                clear_tool_str = "[dim]N/A[/dim]"
                complete_tool_str = "[dim]N/A[/dim]"
                correct_resp_str = "[dim]N/A[/dim]"

            table.add_row(
                result.test_case_id,
                answer_match_str,
                fair_chance_str,
                clear_instr_str,
                complete_instr_str,
                clear_tool_str,
                complete_tool_str,
                correct_resp_str,
                all_tools_str,
                status,
            )

        console.print(table)

    def display_feasibility_table(self) -> None:
        """Display feasibility results in a formatted table."""
        if not self.feasibility_results:
            return  # Don't display anything if no feasibility data

        # Create feasibility table
        table = Table(title="Test Case Feasibility Analysis")
        table.add_column("Test Case ID", style="cyan", no_wrap=True)
        table.add_column("Status", justify="center", width=12)
        table.add_column("Score", justify="center", width=8)
        table.add_column("Clear Instr", justify="center", width=10)
        table.add_column("Complete Instr", justify="center", width=13)
        table.add_column("Clear Tool", justify="center", width=10)
        table.add_column("Complete Tool", justify="center", width=13)
        table.add_column("Tool Coverage", justify="center", width=12)
        table.add_column("Param Deriv", justify="center", width=11)
        table.add_column("Workflow", justify="center", width=8)
        table.add_column("Response Gen", justify="center", width=12)
        table.add_column("Missing Tools", justify="center", width=13)
        table.add_column("Response Gaps", justify="center", width=13)

        # Add rows
        for result in sorted(self.feasibility_results, key=lambda x: x.test_case_id):
            data = result.feasibility_data

            # Format status with colors
            if data.feasibility_status == "feasible":
                status_str = "[bold green]Feasible[/bold green]"
            elif data.feasibility_status == "questionable":
                status_str = "[yellow]Questionable[/yellow]"
            else:  # infeasible
                status_str = "[red]Infeasible[/red]"

            # Format score with colors
            score = data.feasibility_score
            if score >= 0.8:
                score_str = f"[green]{score:.2f}[/green]"
            elif score >= 0.6:
                score_str = f"[yellow]{score:.2f}[/yellow]"
            else:
                score_str = f"[red]{score:.2f}[/red]"

            # Format boolean values with colors
            detailed = data.feasibility_detailed
            clear_instr_str = (
                "[green]✅[/green]" if detailed.clear_instruction else "[red]❌[/red]"
            )
            complete_instr_str = (
                "[green]✅[/green]"
                if detailed.complete_instruction
                else "[red]❌[/red]"
            )
            clear_tool_str = (
                "[green]✅[/green]"
                if detailed.clear_tool_description
                else "[red]❌[/red]"
            )
            complete_tool_str = (
                "[green]✅[/green]"
                if detailed.complete_tool_description
                else "[red]❌[/red]"
            )
            tool_coverage_str = (
                "[green]✅[/green]" if detailed.tool_coverage else "[red]❌[/red]"
            )
            param_deriv_str = (
                "[green]✅[/green]"
                if detailed.parameter_derivability
                else "[red]❌[/red]"
            )
            workflow_str = (
                "[green]✅[/green]" if detailed.workflow_coherence else "[red]❌[/red]"
            )

            # Handle response generation feasible (may not exist in older data)
            if detailed.response_generation_feasible is not None:
                response_gen_str = (
                    "[green]✅[/green]"
                    if detailed.response_generation_feasible
                    else "[red]❌[/red]"
                )
            else:
                response_gen_str = "[dim]N/A[/dim]"

            # Format missing tools
            if data.missing_tools:
                missing_tools_str = f"[red]{len(data.missing_tools)}[/red]"
            else:
                missing_tools_str = "[green]0[/green]"

            # Format response generation gaps
            if data.response_generation_gaps and len(data.response_generation_gaps) > 0:
                response_gaps_str = f"[red]{len(data.response_generation_gaps)}[/red]"
            else:
                response_gaps_str = "[green]0[/green]"

            table.add_row(
                result.test_case_id,
                status_str,
                score_str,
                clear_instr_str,
                complete_instr_str,
                clear_tool_str,
                complete_tool_str,
                tool_coverage_str,
                param_deriv_str,
                workflow_str,
                response_gen_str,
                missing_tools_str,
                response_gaps_str,
            )

        console.print(table)

    def display_statistics(self) -> None:
        """Display comprehensive statistics."""
        if not self.results:
            console.print("📊 [yellow]No data available for statistics[/yellow]")
            return

        stats = self.calculate_statistics()

        # Create statistics panel
        stats_content = []
        stats_content.append(f"[bold]Total Test Cases:[/bold] {stats.total_cases}")
        stats_content.append("")

        # Success rates
        stats_content.append("[bold cyan]Success Rates:[/bold cyan]")
        stats_content.append(
            f"  Answer Match:     {stats.answer_match_count:2d}/{stats.total_cases:2d} ({stats.answer_match_rate:5.1f}%)"
        )
        stats_content.append(
            f"  Fair Chance:      {stats.fair_chance_count:2d}/{stats.total_cases:2d} ({stats.fair_chance_rate:5.1f}%)"
        )
        stats_content.append(
            f"  All Tools Called: {stats.all_tools_called_count:2d}/{stats.total_cases:2d} ({stats.all_tools_called_rate:5.1f}%)"
        )
        stats_content.append(
            f"  [bold green]Perfect Match:    {stats.perfect_match_count:2d}/{stats.total_cases:2d} ({stats.perfect_match_rate:5.1f}%)[/bold green]"
        )
        stats_content.append("")

        # Tool call statistics
        stats_content.append("[bold cyan]Tool Call Analysis:[/bold cyan]")
        stats_content.append(
            f"  Avg Expected Calls: {stats.avg_expected_tool_calls:.2f}"
        )
        stats_content.append(f"  Avg Actual Calls:   {stats.avg_actual_tool_calls:.2f}")
        stats_content.append(
            f"  Call Count Match:   {stats.tool_call_match_count:2d}/{stats.total_cases:2d} ({stats.tool_call_match_rate:5.1f}%)"
        )

        # Fair chance detailed statistics (if available)
        if stats.fair_chance_detailed_available > 0:
            stats_content.append("")
            stats_content.append(
                "[bold cyan]Fair Chance Detailed Analysis:[/bold cyan]"
            )
            stats_content.append(
                f"  Cases with Details: {stats.fair_chance_detailed_available:2d}/{stats.total_cases:2d}"
            )
            stats_content.append(
                f"  Clear Instruction:      {stats.clear_instruction_count:2d}/{stats.fair_chance_detailed_available:2d} ({stats.clear_instruction_rate:5.1f}%)"
            )
            stats_content.append(
                f"  Complete Instruction:   {stats.complete_instruction_count:2d}/{stats.fair_chance_detailed_available:2d} ({stats.complete_instruction_rate:5.1f}%)"
            )
            stats_content.append(
                f"  Clear Tool Description: {stats.clear_tool_description_count:2d}/{stats.fair_chance_detailed_available:2d} ({stats.clear_tool_description_rate:5.1f}%)"
            )
            stats_content.append(
                f"  Complete Tool Desc:     {stats.complete_tool_description_count:2d}/{stats.fair_chance_detailed_available:2d} ({stats.complete_tool_description_rate:5.1f}%)"
            )
            stats_content.append(
                f"  Correct Tools Response: {stats.correct_tools_response_count:2d}/{stats.fair_chance_detailed_available:2d} ({stats.correct_tools_response_rate:5.1f}%)"
            )

        console.print(
            Panel(
                "\n".join(stats_content),
                title="📊 Evaluation Statistics",
                border_style="blue",
            )
        )

    def get_results_summary(self) -> Dict:
        """Get results summary as dictionary for programmatic access."""
        stats = self.calculate_statistics()

        # Add summary of detailed data availability
        detailed_summary = {
            "total_with_detailed_data": stats.fair_chance_detailed_available,
            "detailed_data_coverage": stats.fair_chance_detailed_available
            / len(self.results)
            * 100
            if self.results
            else 0.0,
        }

        return {
            "total_cases": len(self.results),
            "statistics": stats.dict(),
            "detailed_data_summary": detailed_summary,
            "test_cases": [
                {
                    "id": result.test_case_id,
                    "evaluation_data": result.evaluation_data.dict(),
                    "file_path": str(result.evaluation_path),
                    "has_detailed_data": result.evaluation_data.fair_chance_detailed
                    is not None,
                }
                for result in self.results
            ],
        }
