# Test Case Evaluation Statistics Tool

A CLI tool that analyzes test case evaluation JSON files and displays comprehensive statistics and formatted tables.

## Quick Start

```bash
# Analyze test case evaluations for an agent
./scripts/testcase-stats.sh external_teleco_agent

# Verbose output with table only
./scripts/testcase-stats.sh external_teleco_agent --verbose --output-format table

# JSON export for analysis
./scripts/testcase-stats.sh external_teleco_agent --output-format json
```

## What It Does

The tool scans for `TC-*-evaluation.json` files in the specified agent's `test_cases/` directory and provides:

- **Formatted Table**: Shows all test cases with color-coded evaluation results
- **Success Rate Statistics**: Answer match, fair chance, all tools called percentages
- **Perfect Match Analysis**: Cases where all evaluation criteria passed
- **Tool Call Analysis**: Expected vs actual tool call statistics
- **JSON Export**: Complete data for programmatic analysis

## Evaluation Metrics

Each evaluation file contains:
- `answer_match`: Whether the agent provided correct answer
- `fair_chance`: Whether the agent had fair opportunity to succeed  
- `expected_tool_calls`: Number of tool calls expected
- `actual_tool_calls`: Number of tool calls made
- `all_tools_were_called`: Whether all required tools were used

## Requirements

- Agent directory with `test_cases/` subdirectory
- Evaluation files following pattern: `TC-*-evaluation.json`
- `uv` package manager installed

## Example Output

```
┏━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Test Case ID ┃ Answer Match ┃ Fair Chance ┃ Expected Calls ┃ Actual Calls ┃ All Tools Called ┃   Status   ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ TC-067       │      ✅      │     ✅      │              1 │            1 │       ✅        │ ✅ Perfect │
│ TC-069       │      ✅      │     ✅      │              2 │            2 │       ✅        │ ✅ Perfect │
└──────────────┴──────────────┴─────────────┴────────────────┴──────────────┴─────────────────┴────────────┘

Perfect Match Rate: 50.0% (3/6 cases)
```

For more details, see `features/2025-01-07-testcase-evaluation-stats.md`. 