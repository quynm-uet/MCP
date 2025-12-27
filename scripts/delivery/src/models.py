"""Pydantic models for input/output data structures."""

from typing import Any

from pydantic import BaseModel, Field


class ToolInteraction(BaseModel):
    """A single tool interaction in the golden path."""

    tool: str
    parameters: dict[str, Any]


class GoldenPath(BaseModel):
    """Golden path with expected tool interactions."""

    tool_interactions: list[ToolInteraction] = Field(default_factory=list)


class OutputCase(BaseModel):
    """Output testcase format matching the existing testcase JSON structure."""

    testcase_id: str
    first_user_message: str = Field(
        ...,
        description="First user message (note: 'messame' is intentional to match existing format)",
    )
    user_context: str
    data_patch: dict[str, Any] = Field(default_factory=dict)
    golden_path: GoldenPath = Field(default_factory=GoldenPath)
    enable_user_llm: bool = True


class SpreadsheetRow(BaseModel):
    """Input row from the spreadsheet."""

    test_case_internal_id: str = Field(..., alias="Test Case Internal ID")
    domain: str | None = Field(None, alias="Domain")
    initial_user_intention: str | None = Field(None, alias="Initial User Intention")
    user_agent_instructions: str | None = Field(None, alias="User Agent Instructions")
    data_patch: str | None = Field(None, alias="Data Patch")
    golden_actions: str | None = Field(None, alias="Golden Actions")

    model_config = {"populate_by_name": True}


class ConversionSummary(BaseModel):
    """Summary of conversion process."""

    total_input_records: int
    total_output_testcases: int
    deduplicated_count: int
    output_directory: str
    testcase_ids: list[str]


class ProcessingResult(BaseModel):
    """Result of processing a single testcase."""

    testcase_id: str
    success: bool
    error_message: str | None = None
    testcase: OutputCase | None = None
