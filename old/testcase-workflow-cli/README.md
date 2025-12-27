# Test Case Improvement Workflow CLI

A CLI tool that automates the three-step test case improvement workflow and provides analysis-driven improvements for the mock tools project.

## Overview

This tool provides two main functionalities:

### 1. Test Case Workflow Automation
Orchestrates the complete test case improvement process:

1. **Improve Test Case**: Run Claude to analyze and improve the test case using the improvement workflow
2. **Execute Test Case**: Run the test case through the CLI wrapper to generate a transcript
3. **Evaluate Transcript**: Run Claude to evaluate the generated transcript and create an evaluation report

### 2. Evaluation-Based Improvements
Analyzes existing evaluation results and uses Claude to improve agent components:

- **Agent Instructions**: Improve clarity and completeness of agent instructions
- **Tool Descriptions**: Enhance tool descriptions and parameter documentation
- **Test Cases**: Fix incorrect tool responses and improve test case quality

## Installation

From the project root directory:

```bash
cd testcase-workflow-cli
uv pip install -e .
```

Or use the provided shell script wrapper (recommended).

## Usage

### Test Case Workflow Automation

#### Python CLI (Direct)

```bash
# From testcase-workflow-cli directory
uv run testcase_workflow external_teleco_agent/test_cases/TC-053.json

# With options
uv run testcase_workflow external_teleco_agent/test_cases/TC-053.json --verbose
uv run testcase_workflow external_teleco_agent/test_cases/TC-053.json --dry-run
```

#### Shell Script Wrapper (Recommended)

```bash
# From project root
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json

# With options
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json --verbose
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json --dry-run
```

### Evaluation-Based Improvements

#### Improve Agent Instructions

```bash
# Improve agent instructions based on evaluation results
uv run testcase_improve external_teleco_agent --improve-instruction

# For specific test cases only
uv run testcase_improve external_teleco_agent --improve-instruction --test-case-numbers TC-001,TC-002

# Dry run to see what would be improved
uv run testcase_improve external_teleco_agent --improve-instruction --dry-run
```

#### Improve Tool Descriptions

```bash
# Improve tool descriptions based on evaluation results
uv run testcase_improve external_teleco_agent --improve-tools-description

# Combine with instruction improvements
uv run testcase_improve external_teleco_agent --improve-instruction --improve-tools-description
```

#### Improve Test Cases

```bash
# Fix test case issues identified in evaluations
uv run testcase_improve external_teleco_agent --improve-testcase

# Improve all components at once
uv run testcase_improve external_teleco_agent --improve-instruction --improve-tools-description --improve-testcase
```

#### Analysis and Statistics

```bash
# View evaluation statistics for an agent
uv run testcase_stats external_teleco_agent

# Verbose output with detailed analysis
uv run testcase_stats external_teleco_agent --verbose
```

## Command Line Options

### Required Arguments

- `TESTCASE`: Path to the test case JSON file (must follow pattern `TC-*.json`)

### Optional Arguments

- `--verbose`, `-v`: Enable verbose output for all commands
- `--dry-run`: Show what would be executed without running commands
- `--project-root PATH`: Override project root directory (auto-detected by default)
- `--claude-path PATH`: Path to Claude CLI executable (default: `claude`)
- `--no-skip-permissions`: Don't add `--dangerously-skip-permissions` to Claude commands

## Workflow Steps

### Step 1: Improve Test Case

Executes:
```bash
claude -p 'improve @{testcase} using @.cursor/rules/testcase_improvement_workflow.mdc' --dangerously-skip-permissions
```

This step analyzes the test case for:
- Parameter extraction issues
- Non-derivable tool call chains
- Missing context in user prompts
- Tool sequence clarity

### Step 2: Execute Test Case

Executes:
```bash
./scripts/cli_wrapper.sh -s {testcase}
```

This step:
- Starts the mock server
- Runs the test case through the CLI client
- Generates a transcript file (`TC-XXX-transcript.txt`)
- Shuts down the server

### Step 3: Evaluate Transcript

Executes:
```bash
claude -p 'eval @{transcript} using @.cursor/rules/transcript_eval.mdc' --dangerously-skip-permissions
```

This step:
- Analyzes the generated transcript
- Evaluates agent performance
- Creates an evaluation report (`TC-XXX-evaluation-report.md`)

## Generated Files

After successful execution, you'll find these files in the test case directory:

- `TC-XXX-transcript.txt`: Conversation transcript from test execution
- `TC-XXX-evaluation-report.md`: Detailed evaluation report with recommendations

## Requirements

### System Dependencies

- **Python 3.10+**: Required for the CLI module
- **uv**: Python package manager - [Installation Guide](https://docs.astral.sh/uv/)
- **Claude CLI**: Anthropic's Claude CLI tool - [Installation Guide](https://docs.anthropic.com/claude/docs/claude-cli)

### Project Dependencies

The tool requires these files to exist in the project:

- `.cursor/rules/testcase_improvement_workflow.mdc`: Test case improvement workflow rules
- `.cursor/rules/transcript_eval.mdc`: Transcript evaluation rules  
- `scripts/cli_wrapper.sh`: CLI wrapper script for test execution

## Examples

### Basic Usage

```bash
# Run workflow for TC-053
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json
```

### Dry Run (Preview Commands)

```bash
# See what would be executed without running
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json --dry-run
```

### Verbose Output

```bash
# Show detailed output from all steps
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json --verbose
```

### Custom Claude Path

```bash
# Use custom Claude CLI path
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json --claude-path /usr/local/bin/claude
```

## Troubleshooting

### Common Issues

1. **"Command not found: claude"**
   - Install Claude CLI: Follow [Anthropic's installation guide](https://docs.anthropic.com/claude/docs/claude-cli)
   - Use `--claude-path` to specify custom path

2. **"Missing required files"**
   - Ensure you're running from the project root directory
   - Check that cursor rules files exist in `.cursor/rules/`

3. **"Test case file must follow pattern 'TC-*.json'"**
   - Ensure your test case file name starts with `TC-` and ends with `.json`
   - Example: `TC-053.json`

4. **"uv is not installed"**
   - Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`

### Debugging

Use the `--verbose` flag to see detailed output from each step:

```bash
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json --verbose
```

Use `--dry-run` to preview commands without execution:

```bash
./scripts/testcase-workflow.sh external_teleco_agent/test_cases/TC-053.json --dry-run
```

## Development

### Project Structure

```
testcase-workflow-cli/
├── README.md              # This file
├── pyproject.toml         # Python project configuration
└── src/
    ├── __init__.py        # Package initialization
    ├── main.py            # Workflow CLI entry point
    ├── improving_main.py  # Improvement CLI entry point
    ├── stats_main.py      # Statistics CLI entry point
    ├── implement_main.py  # Tool implementation CLI entry point
    ├── config.py          # Configuration management
    ├── workflow.py        # Workflow orchestration
    ├── improving.py       # Evaluation-based improvements
    ├── stats.py           # Evaluation statistics analysis
    └── tool_implementer.py # Tool implementation logic
```

### Running Tests

```bash
cd testcase-workflow-cli
uv run pytest
```

### Code Quality

```bash
# Linting
uv run ruff check src/

# Type checking
uv run pyright src/
```

## Integration

This tool is designed to work with the existing mock tools infrastructure:

- Uses the same CLI wrapper script (`scripts/cli_wrapper.sh`)
- Follows the same test case naming conventions
- Integrates with the cursor rules system
- Generates standard transcript and evaluation files

## Contributing

When making changes:

1. Update the version in `pyproject.toml`
2. Test with multiple test cases
3. Update documentation if adding new features
4. Follow the existing code style and patterns 