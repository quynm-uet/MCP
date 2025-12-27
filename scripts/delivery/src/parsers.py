"""Parsers for reading spreadsheet data from various sources."""

import csv
import json
import os
import sys
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .models import GoldenPath, OutputCase, SpreadsheetRow, ToolInteraction


def read_csv_file(csv_path: Path) -> list[dict[str, Any]]:
    """
    Read data from CSV file.

    Args:
        csv_path: Path to CSV file

    Returns:
        List of row dictionaries
    """
    rows = []
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows


def read_excel_file(excel_path: Path, sheet_name: str | None = None) -> list[dict[str, Any]]:
    """
    Read data from Excel file.

    Args:
        excel_path: Path to Excel file
        sheet_name: Name of sheet to read (default: first sheet)

    Returns:
        List of row dictionaries
    """
    try:
        import pandas as pd
    except ImportError:
        print("ERROR: pandas is required for Excel support")
        print("Install with: pip install pandas openpyxl")
        sys.exit(1)

    if sheet_name:
        df = pd.read_excel(excel_path, sheet_name=sheet_name)
    else:
        df = pd.read_excel(excel_path)

    # Convert DataFrame to list of dicts
    rows = df.to_dict("records")

    # Clean up NaN values
    cleaned_rows = []
    for row in rows:
        cleaned_row = {}
        for key, value in row.items():
            # Replace NaN with None
            if pd.isna(value):
                cleaned_row[key] = None
            else:
                cleaned_row[key] = value
        cleaned_rows.append(cleaned_row)

    return cleaned_rows


def read_google_sheet(sheet_id: str, gid: str | None = None) -> list[dict[str, Any]]:
    """
    Read data from Google Sheets using API.

    Args:
        sheet_id: Google Sheets document ID
        gid: Specific sheet ID (optional)

    Returns:
        List of row dictionaries
    """
    try:
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials
    except ImportError:
        print("ERROR: gspread and oauth2client are required for Google Sheets API")
        print("Install with: pip install gspread oauth2client")
        sys.exit(1)

    # Setup credentials
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive",
    ]

    # Look for credentials file
    creds_paths = [
        "credentials.json",
        "service_account.json",
        os.path.expanduser("~/.config/gspread/credentials.json"),
    ]

    creds_file = None
    for path in creds_paths:
        if os.path.exists(path):
            creds_file = path
            break

    if not creds_file:
        print("ERROR: Google Sheets credentials file not found")
        print("Please download credentials.json from Google Cloud Console")
        sys.exit(1)

    creds = ServiceAccountCredentials.from_json_keyfile_name(creds_file, scope)
    client = gspread.authorize(creds)

    # Open spreadsheet
    spreadsheet = client.open_by_key(sheet_id)

    # Get specific worksheet by gid or first sheet
    if gid:
        worksheet = None
        for sheet in spreadsheet.worksheets():
            if str(sheet.id) == str(gid):
                worksheet = sheet
                break
        if not worksheet:
            print(f"ERROR: Sheet with gid {gid} not found")
            sys.exit(1)
    else:
        worksheet = spreadsheet.sheet1

    # Get all records
    return worksheet.get_all_records()


def parse_data_patch(data_patch_str: str | None) -> dict[str, Any]:
    """Parse Data Patch string to JSON object."""
    if not data_patch_str or data_patch_str.strip() == "":
        return {}

    try:
        return json.loads(data_patch_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse Data Patch: {e}") from e


def parse_golden_actions(golden_actions_str: str | None) -> list[ToolInteraction]:
    """
    Parse Golden Actions string into list of tool interactions.

    Format: "tool_name: {json_params}\ntool_name2: {json_params2}"

    Returns:
        List of ToolInteraction objects
    """
    if not golden_actions_str or golden_actions_str.strip() == "":
        return []

    tool_interactions = []
    lines = golden_actions_str.strip().split("\n")

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if ": " not in line:
            continue

        tool_name, params_str = line.split(": ", 1)
        tool_name = tool_name.strip()

        try:
            params = json.loads(params_str)
            tool_interactions.append(ToolInteraction(tool=tool_name, parameters=params))
        except json.JSONDecodeError:
            continue

    return tool_interactions


def convert_row_to_testcase(row: dict[str, Any]) -> OutputCase:
    """
    Convert a spreadsheet row to OutputCase format.

    Args:
        row: Raw dictionary from spreadsheet

    Returns:
        OutputCase object

    Raises:
        ValidationError: If required fields are missing or invalid
    """
    # Parse spreadsheet row with Pydantic
    spreadsheet_row = SpreadsheetRow.model_validate(row)

    # Parse data patch
    data_patch = parse_data_patch(spreadsheet_row.data_patch)

    # Filter out knowledge_base_models_articles if present
    data_patch.pop("external_retail_toolset_knowledge_base_models_articles", None)

    # Parse golden actions
    tool_interactions = parse_golden_actions(spreadsheet_row.golden_actions)

    # Build OutputCase
    return OutputCase(
        testcase_id=spreadsheet_row.test_case_internal_id,
        first_user_message=spreadsheet_row.initial_user_intention or "",
        user_context=spreadsheet_row.user_agent_instructions or "",
        data_patch=data_patch,
        golden_path=GoldenPath(tool_interactions=tool_interactions),
        enable_user_llm=True,
    )


def parse_csv(csv_path: Path) -> list[OutputCase]:
    """
    Parse a CSV file and convert all rows to OutputCase objects.

    Args:
        csv_path: Path to CSV file

    Returns:
        List of OutputCase objects
    """
    rows = read_csv_file(csv_path)
    testcases = []
    for row in rows:
        testcase = convert_row_to_testcase(row)
        testcases.append(testcase)
    return testcases
