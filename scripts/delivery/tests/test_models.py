"""Tests for Pydantic models."""

import pytest
from pydantic import ValidationError

from src.models import (
    ConversionSummary,
    GoldenPath,
    OutputCase,
    ProcessingResult,
    SpreadsheetRow,
    ToolInteraction,
)


class TestToolInteraction:
    """Tests for ToolInteraction model."""

    def test_create_tool_interaction(self) -> None:
        """Test creating a valid tool interaction."""
        interaction = ToolInteraction(
            tool="get_order",
            parameters={"order_id": "ORD-123"},
        )
        assert interaction.tool == "get_order"
        assert interaction.parameters == {"order_id": "ORD-123"}

    def test_tool_interaction_empty_parameters(self) -> None:
        """Test tool interaction with empty parameters."""
        interaction = ToolInteraction(tool="list_orders", parameters={})
        assert interaction.tool == "list_orders"
        assert interaction.parameters == {}


class TestGoldenPath:
    """Tests for GoldenPath model."""

    def test_create_golden_path_with_interactions(self) -> None:
        """Test creating golden path with tool interactions."""
        interactions = [
            ToolInteraction(tool="get_order", parameters={"order_id": "ORD-123"}),
            ToolInteraction(tool="create_rma", parameters={"order_id": "ORD-123"}),
        ]
        golden_path = GoldenPath(tool_interactions=interactions)
        assert len(golden_path.tool_interactions) == 2

    def test_create_empty_golden_path(self) -> None:
        """Test creating golden path with default empty list."""
        golden_path = GoldenPath()
        assert golden_path.tool_interactions == []


class TestOutputCaseModel:
    """Tests for OutputCase model."""

    def test_create_testcase(self) -> None:
        """Test creating a valid testcase."""
        testcase = OutputCase(
            testcase_id="ST002-001",
            first_user_message="Hello, I need help",
            user_context="Persona: Test User",
            data_patch={"key": "value"},
            golden_path=GoldenPath(),
            enable_user_llm=True,
        )
        assert testcase.testcase_id == "ST002-001"
        assert testcase.first_user_message == "Hello, I need help"
        assert testcase.enable_user_llm is True

    def test_testcase_serialization(self) -> None:
        """Test testcase model_dump output."""
        testcase = OutputCase(
            testcase_id="ST001-001",
            first_user_message="Test query",
            user_context="Test context",
        )
        data = testcase.model_dump()
        assert data["testcase_id"] == "ST001-001"
        assert data["enable_user_llm"] is True
        assert "golden_path" in data


class TestSpreadsheetRow:
    """Tests for SpreadsheetRow model."""

    def test_parse_spreadsheet_row(self, sample_spreadsheet_row: dict) -> None:
        """Test parsing a valid spreadsheet row."""
        row = SpreadsheetRow.model_validate(sample_spreadsheet_row)
        assert row.test_case_internal_id == "ST002-001"
        assert row.domain == "Returns"

    def test_parse_spreadsheet_row_with_aliases(self) -> None:
        """Test parsing with column name aliases."""
        data = {
            "Test Case Internal ID": "ST003-001",
            "Domain": "Billing",
            "Initial User Intention": "Check my bill",
            "User Agent Instructions": "Test context",
            "Data Patch": "{}",
            "Golden Actions": None,
        }
        row = SpreadsheetRow.model_validate(data)
        assert row.test_case_internal_id == "ST003-001"
        assert row.initial_user_intention == "Check my bill"

    def test_spreadsheet_row_missing_required(self) -> None:
        """Test that missing required field raises error."""
        with pytest.raises(ValidationError):
            SpreadsheetRow.model_validate({})


class TestConversionSummary:
    """Tests for ConversionSummary model."""

    def test_create_summary(self) -> None:
        """Test creating conversion summary."""
        summary = ConversionSummary(
            total_input_records=100,
            total_output_testcases=20,
            deduplicated_count=5,
            output_directory="/path/to/output",
            testcase_ids=["ST001-001", "ST002-001"],
        )
        assert summary.total_input_records == 100
        assert len(summary.testcase_ids) == 2


class TestProcessingResult:
    """Tests for ProcessingResult model."""

    def test_successful_result(self) -> None:
        """Test creating successful processing result."""
        testcase = OutputCase(
            testcase_id="ST001-001",
            first_user_message="Test",
            user_context="Context",
        )
        result = ProcessingResult(
            testcase_id="ST001-001",
            success=True,
            testcase=testcase,
        )
        assert result.success is True
        assert result.testcase is not None
        assert result.error_message is None

    def test_failed_result(self) -> None:
        """Test creating failed processing result."""
        result = ProcessingResult(
            testcase_id="ST001-001",
            success=False,
            error_message="Failed to parse data patch",
        )
        assert result.success is False
        assert result.testcase is None
        assert "parse" in result.error_message
