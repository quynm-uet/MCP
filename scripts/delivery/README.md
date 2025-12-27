# Delivery Test Case Converter

Convert spreadsheet test cases into testcase JSON files for the test framework.

## Overview

This tool converts Excel/CSV spreadsheets containing test case definitions into standardized testcase JSON files that can be used with the ThinkingBox test framework.

```
Excel/CSV → Testcase JSON files
    ↓              ↓
  Input         Output
```

## Features

- ✅ Support for multiple input formats (CSV, Excel)
- ✅ Automatic testcase ID extraction and deduplication
- ✅ Parses Data Patch and Golden Actions fields
- ✅ Generates JSON files matching the testcase format
- ✅ Automatic Python environment management with `uv`
- ✅ Pydantic models for data validation
- ✅ Typer CLI for easy usage

## Prerequisites

### Install uv

This project uses [uv](https://docs.astral.sh/uv/) for fast Python package management.

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with pip
pip install uv

# Or with Homebrew
brew install uv
```

## Quick Start

The easiest way to convert your spreadsheet:

```bash
# Using the shell script (recommended)
./run_pipeline.sh input.xlsx

# Or with options
./run_pipeline.sh -s "Sheet Name" -o ./output input.xlsx
```

The script will automatically:
1. Check if `uv` is installed
2. Create a virtual environment if needed
3. Install/sync all dependencies
4. Run the conversion

## CLI Usage

### Direct CLI Usage

```bash
cd scripts/delivery

# Basic usage
uv run delivery input.xlsx

# With options
uv run delivery input.xlsx --output ./testcases
uv run delivery input.xlsx --sheet "Sheet Name" --output ./testcases
uv run delivery data.csv -o ./testcases
```

### Options

```
Usage: delivery [OPTIONS] INPUT_FILE

Arguments:
  INPUT_FILE  Path to input file (CSV or Excel) [required]

Options:
  -o, --output PATH    Output directory for all outputs [default: ./output]
  -s, --sheet TEXT     Excel sheet name (default: first sheet)
  --scenario TEXT      Scenario name for the generated test file [default: sandbox_external_retail]
  --test-file TEXT     Name of the generated Python test file [default: test_external_retail_delivery.py]
  --help               Show this message and exit.
```

## Input Format

The spreadsheet should have these columns:

| Column | Required | Description |
|--------|----------|-------------|
| Test Case Internal ID | Yes | Unique identifier (e.g., "ST002-001") |
| Domain | No | Test domain category |
| Initial User Intention | No | The first user message |
| User Agent Instructions | No | Context/persona for the agent |
| Data Patch | No | JSON string with mock data |
| Golden Actions | No | Expected tool calls (format: `tool_name: {params}`) |

### Example Data Patch

```json
{
  "zendesk_users": [...],
  "orders": [...],
  "customers": [...]
}
```

### Example Golden Actions

```
get_order: {"order_id": "ORD-123"}
create_rma: {"order_id": "ORD-123", "reason": "defective"}
```

## Output Format

The tool generates a Python test file and individual JSON files for each test case:

```
output/
├── test_external_retail_delivery.py   # Generated Python test file
└── testcases/                          # Testcase JSON files
    ├── ST002-001.json
    ├── ST006-001.json
    ├── ST013-001.json
    └── ...
```

Each JSON file matches the testcase format:

```json
{
    "testcase_id": "ST002-001",
    "first_user_message": "Hi, I need help with my order",
    "user_context": "Persona: Customer service representative...",
    "data_patch": {
        "orders": [...],
        "customers": [...]
    },
    "golden_path": {
        "tool_interactions": [
            {
                "tool": "get_order",
                "parameters": {"order_id": "ORD-123"}
            }
        ]
    },
    "enable_user_llm": true
}
```

## Development

### Setup Environment

```bash
cd scripts/delivery

# Create virtual environment and install dependencies
uv sync
```

### Run Tests

```bash
cd scripts/delivery
uv run pytest tests/ -v
```

### Project Structure

```
scripts/delivery/
├── src/
│   ├── __init__.py      # Package init
│   ├── cli.py           # Typer CLI
│   ├── converter.py     # Main conversion logic
│   ├── models.py        # Pydantic models
│   └── parsers.py       # Spreadsheet parsers
├── tests/
│   ├── conftest.py      # Test fixtures
│   ├── test_models.py   # Model tests
│   ├── test_parsers.py  # Parser tests
│   └── test_converter.py # Converter tests
├── pyproject.toml       # Project configuration
├── run_pipeline.sh      # Shell wrapper script
└── README.md            # This file
```

### Adding New Dependencies

```bash
# Add a dependency
uv add package-name

# Add a dev dependency
uv add --dev package-name
```

## Troubleshooting

### Issue: "uv: command not found"

Install uv:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then restart your terminal or run:
```bash
source ~/.bashrc  # or ~/.zshrc
```

### Issue: Empty or missing data

- Check that your CSV/Excel has headers in the first row
- Verify the sheet name if using Excel with `--sheet`
- Ensure required column "Test Case Internal ID" exists

### Issue: Duplicate test case IDs

The tool automatically deduplicates by Test Case Internal ID, keeping the first occurrence.

## Notes

- Empty cells are converted to `null` or empty strings
- All data types are preserved (numbers, strings, booleans)
- Generated files use UTF-8 encoding
- Data Patch is automatically parsed from string to JSON object
- Golden Actions are parsed into tool_interactions format
- The `first_user_message` field name preserves the typo from the original format
