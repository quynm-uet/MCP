"""Main converter logic for processing spreadsheet data into testcases."""

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .models import ConversionSummary, OutputCase, ProcessingResult
from .parsers import convert_row_to_testcase, read_csv_file, read_excel_file
from .test_generator import generate_test_file


def deduplicate_rows(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Group rows by Test Case Internal ID."""
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for row in rows:
        test_case_id = row.get("Test Case Internal ID", "unknown")
        grouped[test_case_id].append(row)

    return dict(grouped)


def process_testcase(row: dict[str, Any]) -> ProcessingResult:
    """
    Process a single spreadsheet row into a testcase.

    Args:
        row: Raw spreadsheet row

    Returns:
        ProcessingResult with success status and testcase or error
    """
    test_case_id = row.get("Test Case Internal ID", "unknown")

    try:
        testcase = convert_row_to_testcase(row)
        return ProcessingResult(testcase_id=test_case_id, success=True, testcase=testcase)
    except ValidationError as e:
        return ProcessingResult(
            testcase_id=test_case_id,
            success=False,
            error_message=f"Validation error: {e}",
        )
    except ValueError as e:
        return ProcessingResult(testcase_id=test_case_id, success=False, error_message=str(e))
    except Exception as e:
        return ProcessingResult(
            testcase_id=test_case_id,
            success=False,
            error_message=f"Unexpected error: {e}",
        )


def convert_spreadsheet_to_testcases(
    input_path: Path,
    output_dir: Path,
    sheet_name: str | None = None,
    scenario: str = "sandbox_external_retail",
    test_file_name: str = "test_external_retail_delivery.py",
) -> ConversionSummary:
    """
    Convert spreadsheet to testcase JSON files and Python test file.

    Args:
        input_path: Path to input file (CSV or Excel)
        output_dir: Output directory for all outputs
        sheet_name: Excel sheet name (optional)
        scenario: Scenario name for test file (default: sandbox_external_retail)
        test_file_name: Name of the generated Python test file

    Returns:
        ConversionSummary with conversion statistics

    Output structure:
        output_dir/
        ├── test_external_retail_delivery.py  # Generated Python test file
        └── testcases/                         # Testcase JSON files
            ├── ST002-001.json
            ├── ST006-001.json
            └── ...
    """
    # Read input file
    suffix = input_path.suffix.lower()
    if suffix == ".csv":
        rows = read_csv_file(input_path)
    elif suffix in (".xlsx", ".xls"):
        rows = read_excel_file(input_path, sheet_name)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    if not rows:
        raise ValueError("No data found in the spreadsheet")

    # Deduplicate by test case ID
    grouped = deduplicate_rows(rows)

    # Create output directories
    output_dir.mkdir(parents=True, exist_ok=True)
    testcases_dir = output_dir / "testcases"
    testcases_dir.mkdir(parents=True, exist_ok=True)

    # Process each unique test case
    testcase_ids: list[str] = []
    testcases: list[OutputCase] = []
    deduplicated_count = 0

    for test_case_id, row_group in sorted(grouped.items()):
        if len(row_group) > 1:
            deduplicated_count += 1

        # Use first row for this test case
        first_row = row_group[0]
        result = process_testcase(first_row)

        if result.success and result.testcase:
            # Write testcase JSON file to testcases subdirectory
            output_file = testcases_dir / f"{test_case_id}.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result.testcase.model_dump(), f, indent=4, ensure_ascii=False)

            testcase_ids.append(test_case_id)
            testcases.append(result.testcase)
        else:
            print(f"Warning: Failed to process {test_case_id}: {result.error_message}")

    # Generate Python test file
    if testcases:
        test_file_path = output_dir / test_file_name
        generate_test_file(testcases, test_file_path, scenario)

    return ConversionSummary(
        total_input_records=len(rows),
        total_output_testcases=len(testcase_ids),
        deduplicated_count=deduplicated_count,
        output_directory=str(output_dir.absolute()),
        testcase_ids=testcase_ids,
    )
