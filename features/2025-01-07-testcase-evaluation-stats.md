# Feature: Test Case Evaluation Statistics

**Status:** Finalized

## Requirements
* Create a Python tool in `testcase-workflow-cli` directory to analyze test case evaluation data
* Create a script wrapper in `scripts` directory (similar to `testcase-workflow.sh`)
* For a specified agent directory, scan all test cases with evaluation JSON files (pattern: `TC-*-evaluation.json`)
* Display evaluation data in a formatted table showing:
  - Test case ID
  - Answer match status
  - Fair chance status
  - Expected vs actual tool calls
  - All tools called status
* Print comprehensive statistics at the end including:
  - Total test cases analyzed
  - Success rates for each metric
  - Summary of tool call accuracy
* Support command-line arguments for agent directory specification
* Provide verbose output option
* Handle missing or malformed evaluation files gracefully

## Relevant Source Code

### Core Files
- `testcase-workflow-cli/src/main.py` - CLI entry point with Click framework, argument parsing patterns
- `testcase-workflow-cli/src/config.py` - Configuration management using Pydantic BaseModel
- `testcase-workflow-cli/pyproject.toml` - Project configuration with dependencies (click, rich, pydantic)

### Related Components/Modules
- `testcase-workflow-cli/src/workflow.py` - Workflow orchestration patterns for file operations
- `scripts/testcase-workflow.sh` - Shell script wrapper pattern with argument parsing and validation
- `external_teleco_agent/test_cases/TC-*-evaluation.json` - Evaluation data structure with 5 fields

### Key Functions/Classes
- `Config` class in `config.py:8` - Configuration management pattern using Pydantic
- `main()` function in `main.py:27` - Click command with argument parsing and path validation
- `console.print()` with Rich library for formatted output and tables
- File discovery pattern using `Path.glob()` for finding evaluation files

### Evaluation JSON Structure
```json
{
    "answer_match": boolean,
    "fair_chance": boolean, 
    "expected_tool_calls": integer,
    "actual_tool_calls": integer,
    "all_tools_were_called": boolean
}
```

### Dependencies Available
- `click>=8.1.0` - Command line interface
- `rich>=13.0.0` - Terminal formatting and tables  
- `pydantic>=2.0.0` - Data validation and configuration
- `python-dotenv>=1.0.0` - Environment variable loading

## Implementation Tasks
- [x] Create Python module in `testcase-workflow-cli/src/` for evaluation analysis
- [x] Add table formatting and statistics calculation logic
- [x] Create command-line interface with argument parsing
- [x] Update `pyproject.toml` to include new command entry point
- [x] Create shell script wrapper in `scripts/` directory
- [x] Add error handling for missing/invalid evaluation files
- [x] Test with existing evaluation data
- [x] Update documentation

## Implementation Details

### Files Created
- `testcase-workflow-cli/src/stats.py` - Core analysis module with Pydantic models and Rich formatting
- `testcase-workflow-cli/src/stats_main.py` - CLI entry point using Click framework
- `scripts/testcase-stats.sh` - Shell script wrapper with argument validation

### Files Modified  
- `testcase-workflow-cli/pyproject.toml` - Added `testcase_stats = "src.stats_main:main"` entry point

### Features Implemented
- **Table Display**: Beautiful formatted table showing all evaluation metrics with color coding
- **Comprehensive Statistics**: Success rates, perfect match rates, tool call analysis
- **Multiple Output Formats**: table, json, both (default)
- **Error Handling**: Graceful handling of missing files, invalid JSON, validation errors
- **Verbose Mode**: Detailed processing information
- **JSON Export**: Complete data export for programmatic analysis

### Usage Examples
```bash
# Basic usage
./scripts/testcase-stats.sh external_teleco_agent

# Verbose with table only
./scripts/testcase-stats.sh external_teleco_agent --verbose --output-format table

# JSON output for analysis
./scripts/testcase-stats.sh external_teleco_agent --output-format json

# Direct Python usage
cd testcase-workflow-cli && uv run testcase_stats ../external_teleco_agent
```

### Test Results
✅ Successfully analyzed 6 evaluation files from external_teleco_agent
✅ Perfect match rate: 50.0% (3/6 cases fully successful)
✅ Graceful handling when no evaluation files exist
✅ All output formats working correctly
✅ Error handling validated for missing directories and invalid data 