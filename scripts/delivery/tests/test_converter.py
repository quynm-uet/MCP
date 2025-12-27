"""Tests for converter functions."""

import json
from pathlib import Path
from typing import Any

import pytest

from src.converter import convert_spreadsheet_to_testcases, deduplicate_rows, process_testcase


class TestDeduplicateRows:
    """Tests for deduplicate_rows function."""

    def test_deduplicate_single_rows(self) -> None:
        """Test that single rows are grouped correctly."""
        rows = [
            {"Test Case Internal ID": "ST001-001", "value": "a"},
            {"Test Case Internal ID": "ST002-001", "value": "b"},
        ]
        result = deduplicate_rows(rows)
        assert len(result) == 2
        assert "ST001-001" in result
        assert "ST002-001" in result

    def test_deduplicate_multiple_rows(self) -> None:
        """Test that duplicate IDs are grouped together."""
        rows = [
            {"Test Case Internal ID": "ST001-001", "value": "a"},
            {"Test Case Internal ID": "ST001-001", "value": "b"},
            {"Test Case Internal ID": "ST002-001", "value": "c"},
        ]
        result = deduplicate_rows(rows)
        assert len(result) == 2
        assert len(result["ST001-001"]) == 2
        assert len(result["ST002-001"]) == 1

    def test_deduplicate_missing_id(self) -> None:
        """Test handling of rows with missing ID."""
        rows = [
            {"Test Case Internal ID": "ST001-001"},
            {"other_field": "value"},  # Missing ID
        ]
        result = deduplicate_rows(rows)
        assert "unknown" in result


class TestProcessTestcase:
    """Tests for process_testcase function."""

    def test_process_valid_row(self, sample_spreadsheet_row: dict) -> None:
        """Test processing a valid row."""
        result = process_testcase(sample_spreadsheet_row)
        assert result.success is True
        assert result.testcase is not None
        assert result.testcase.testcase_id == "ST002-001"

    def test_process_row_with_error(self, sample_spreadsheet_row_invalid_json: dict) -> None:
        """Test processing a row with invalid JSON."""
        result = process_testcase(sample_spreadsheet_row_invalid_json)
        assert result.success is False
        assert result.error_message is not None

    def test_process_minimal_row(self, sample_spreadsheet_row_minimal: dict) -> None:
        """Test processing minimal row succeeds."""
        result = process_testcase(sample_spreadsheet_row_minimal)
        assert result.success is True
        assert result.testcase is not None


class TestConvertSpreadsheetToTestcases:
    """Tests for convert_spreadsheet_to_testcases function."""

    def test_convert_csv_file(self, sample_csv_file: Path, tmp_output_dir: Path) -> None:
        """Test converting a CSV file."""
        summary = convert_spreadsheet_to_testcases(
            sample_csv_file,
            tmp_output_dir,
        )

        assert summary.total_input_records == 2
        assert summary.total_output_testcases == 2
        assert "ST001-001" in summary.testcase_ids
        assert "ST001-002" in summary.testcase_ids

        # Check output files exist in testcases subdirectory
        testcases_dir = tmp_output_dir / "testcases"
        assert testcases_dir.exists()
        assert (testcases_dir / "ST001-001.json").exists()
        assert (testcases_dir / "ST001-002.json").exists()

        # Check Python test file exists
        assert (tmp_output_dir / "test_external_retail_delivery.py").exists()

    def test_convert_creates_output_dir(self, sample_csv_file: Path, tmp_path: Path) -> None:
        """Test that conversion creates output directory."""
        output_dir = tmp_path / "new" / "nested" / "dir"
        assert not output_dir.exists()

        convert_spreadsheet_to_testcases(sample_csv_file, output_dir)

        assert output_dir.exists()
        assert (output_dir / "testcases").exists()

    def test_output_json_format(self, sample_csv_file: Path, tmp_output_dir: Path) -> None:
        """Test that output JSON has correct structure."""
        convert_spreadsheet_to_testcases(sample_csv_file, tmp_output_dir)

        output_file = tmp_output_dir / "testcases" / "ST001-001.json"
        with open(output_file) as f:
            data = json.load(f)

        # Check required fields
        assert "testcase_id" in data
        assert "first_user_message" in data
        assert "user_context" in data
        assert "data_patch" in data
        assert "golden_path" in data
        assert "enable_user_llm" in data

        # Check golden_path structure
        assert "tool_interactions" in data["golden_path"]

    def test_convert_unsupported_format(self, tmp_path: Path, tmp_output_dir: Path) -> None:
        """Test that unsupported format raises error."""
        unsupported_file = tmp_path / "test.txt"
        unsupported_file.write_text("test")

        with pytest.raises(ValueError, match="Unsupported file type"):
            convert_spreadsheet_to_testcases(unsupported_file, tmp_output_dir)

    def test_python_test_file_content(self, sample_csv_file: Path, tmp_output_dir: Path) -> None:
        """Test that generated Python test file has correct content."""
        convert_spreadsheet_to_testcases(sample_csv_file, tmp_output_dir)

        test_file = tmp_output_dir / "test_external_retail_delivery.py"
        content = test_file.read_text()

        # Check for expected content - function names use testcase_id with dashes replaced by underscores
        assert "def test_case_ST001_001" in content
        assert "def test_case_ST001_002" in content
        assert "def validate_database" in content
        assert "TestContext" in content
        assert "Judge" in content
