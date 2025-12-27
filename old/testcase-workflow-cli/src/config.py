"""Configuration management for Test Case Workflow CLI."""

from pathlib import Path
from typing import Optional

from pydantic import BaseModel


class Config(BaseModel):
    """Configuration for the Test Case Workflow CLI."""

    # CLI execution settings
    verbose: bool = False
    dry_run: bool = False
    implement_tools: bool = False
    improve_testcase: bool = False
    override_transcript_eval_rule: Optional[Path] = None
    project_root: Path = Path.cwd()
    no_server_start: bool = False

    # Claude CLI settings
    claude_cli_path: str = "claude"
    claude_skip_permissions: bool = True

    # File paths
    testcase_improvement_rule: str = ".cursor/rules/testcase_improvement_workflow.mdc"
    agent_instruction_improvement_rule: str = (
        ".cursor/rules/agent_instruction_improvement.mdc"
    )
    tools_description_improvement_rule: str = (
        ".cursor/rules/tools_description_improvement.mdc"
    )
    transcript_eval_rule: str = ".cursor/rules/transcript_eval.mdc"  # Default value
    cli_wrapper_script: str = "scripts/cli_wrapper.sh"

    def __init__(self, **data):
        # Handle transcript_eval_rule parameter passed directly
        if "transcript_eval_rule" in data and data["transcript_eval_rule"] is not None:
            # Use the provided transcript_eval_rule
            pass  # Let pydantic handle it normally

        super().__init__(**data)

        # Ensure project_root is absolute
        if not self.project_root.is_absolute():
            self.project_root = self.project_root.resolve()

        # Handle transcript eval rule override (for backward compatibility)
        if self.override_transcript_eval_rule is not None:
            # Convert to string for consistent handling
            self.transcript_eval_rule = str(self.override_transcript_eval_rule)

    def get_absolute_path(self, relative_path: str) -> Path:
        """Get absolute path relative to project root."""
        return self.project_root / relative_path

    def validate_paths(self) -> list[str]:
        """Validate that required files exist. Returns list of missing files."""
        missing = []

        # Check cursor rules
        if not self.get_absolute_path(self.testcase_improvement_rule).exists():
            missing.append(self.testcase_improvement_rule)

        if not self.get_absolute_path(self.agent_instruction_improvement_rule).exists():
            missing.append(self.agent_instruction_improvement_rule)

        if not self.get_absolute_path(self.tools_description_improvement_rule).exists():
            missing.append(self.tools_description_improvement_rule)

        if not self.get_absolute_path(self.transcript_eval_rule).exists():
            missing.append(self.transcript_eval_rule)

        # Check CLI wrapper script
        if not self.get_absolute_path(self.cli_wrapper_script).exists():
            missing.append(self.cli_wrapper_script)

        return missing
