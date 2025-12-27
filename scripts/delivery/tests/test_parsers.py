"""Tests for parser functions."""

from typing import Any

import pytest

from src.parsers import (
    convert_row_to_testcase,
    parse_data_patch,
    parse_golden_actions,
)


class TestParseDataPatch:
    """Tests for parse_data_patch function."""

    def test_parse_valid_json(self) -> None:
        """Test parsing valid JSON data patch."""
        data_patch_str = '{"zendesk_users": [{"id": "101"}]}'
        result = parse_data_patch(data_patch_str)
        assert "zendesk_users" in result
        assert result["zendesk_users"][0]["id"] == "101"

    def test_parse_empty_string(self) -> None:
        """Test parsing empty string returns empty dict."""
        assert parse_data_patch("") == {}
        assert parse_data_patch("   ") == {}

    def test_parse_none_value(self) -> None:
        """Test parsing None returns empty dict."""
        assert parse_data_patch(None) == {}

    def test_parse_invalid_json_raises(self) -> None:
        """Test parsing invalid JSON raises ValueError."""
        with pytest.raises(ValueError, match="Failed to parse"):
            parse_data_patch("invalid json {{{")

    def test_parse_complex_data_patch(self, sample_data_patch: dict) -> None:
        """Test parsing complex data patch structure."""
        import json

        data_patch_str = json.dumps(sample_data_patch)
        result = parse_data_patch(data_patch_str)
        assert "zendesk_users" in result
        assert "external_retail_toolset_oms_models_orders" in result


class TestParseGoldenActions:
    """Tests for parse_golden_actions function."""

    def test_parse_single_action(self) -> None:
        """Test parsing single golden action."""
        golden_str = 'get_order: {"order_id": "ORD-123"}'
        result = parse_golden_actions(golden_str)
        assert len(result) == 1
        assert result[0].tool == "get_order"
        assert result[0].parameters["order_id"] == "ORD-123"

    def test_parse_multiple_actions(self, sample_golden_actions: str) -> None:
        """Test parsing multiple golden actions."""
        result = parse_golden_actions(sample_golden_actions)
        assert len(result) == 2
        assert result[0].tool == "get_order"
        assert result[1].tool == "create_rma"

    def test_parse_empty_string(self) -> None:
        """Test parsing empty string returns empty list."""
        assert parse_golden_actions("") == []
        assert parse_golden_actions("   ") == []

    def test_parse_none_value(self) -> None:
        """Test parsing None returns empty list."""
        assert parse_golden_actions(None) == []

    def test_parse_invalid_format_skipped(self) -> None:
        """Test lines without colon are skipped."""
        golden_str = "invalid line without colon"
        result = parse_golden_actions(golden_str)
        assert result == []

    def test_parse_invalid_json_skipped(self) -> None:
        """Test actions with invalid JSON are skipped."""
        golden_str = "get_order: invalid json"
        result = parse_golden_actions(golden_str)
        assert result == []


class TestConvertRowToTestcase:
    """Tests for convert_row_to_testcase function."""

    def test_convert_valid_row(self, sample_spreadsheet_row: dict) -> None:
        """Test converting a valid spreadsheet row."""
        testcase = convert_row_to_testcase(sample_spreadsheet_row)
        assert testcase.testcase_id == "ST002-001"
        assert "return my laptop" in testcase.first_user_message
        assert len(testcase.golden_path.tool_interactions) == 2

    def test_convert_minimal_row(self, sample_spreadsheet_row_minimal: dict) -> None:
        """Test converting a minimal row with only required fields."""
        testcase = convert_row_to_testcase(sample_spreadsheet_row_minimal)
        assert testcase.testcase_id == "ST001-001"
        assert testcase.first_user_message == ""
        assert testcase.golden_path.tool_interactions == []

    def test_convert_row_invalid_data_patch(
        self, sample_spreadsheet_row_invalid_json: dict
    ) -> None:
        """Test converting row with invalid data patch raises error."""
        with pytest.raises(ValueError, match="Failed to parse"):
            convert_row_to_testcase(sample_spreadsheet_row_invalid_json)

    def test_convert_filters_knowledge_base(self) -> None:
        """Test that knowledge_base_models_articles is filtered out."""
        row = {
            "Test Case Internal ID": "ST001-001",
            "Domain": "Test",
            "Initial User Intention": "Test",
            "User Agent Instructions": "Test",
            "Data Patch": '{"external_retail_toolset_knowledge_base_models_articles": [], "other_key": "value"}',
            "Golden Actions": None,
        }
        testcase = convert_row_to_testcase(row)
        assert "external_retail_toolset_knowledge_base_models_articles" not in testcase.data_patch
        assert "other_key" in testcase.data_patch
