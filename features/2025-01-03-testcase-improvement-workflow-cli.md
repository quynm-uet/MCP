# Feature: Test Case Improvement Workflow CLI

**Status:** Complete

## Requirements
* Create a new CLI module similar to existing `/cli` that automates the test case improvement workflow
* Take a test case file as input argument (e.g., TC-053.json)
* Execute a three-step workflow:
  1. Run Claude to improve the test case using the improvement workflow
  2. Execute the test case using the CLI wrapper script
  3. Run Claude to evaluate the generated transcript
* Create both a Python CLI module and a shell script wrapper
* Handle file path resolution and error handling
* Provide clear output and logging for each step

## Relevant Source Code

### Core CLI Files
- `cli/pyproject.toml` - Project configuration with dependencies (click, rich, mcp, anthropic, openai)
- `cli/src/main.py` - Main CLI entry point with click command parsing and argument validation
- `cli/src/client.py` - MCPTestRunner class that orchestrates LLM and MCP interactions
- `cli/src/config.py` - Configuration management for API keys and settings
- `cli/src/mcp_client.py` - MCP client for tool communication
- `cli/src/llm_clients.py` - LLM client abstraction for Anthropic/OpenAI

### Scripts and Wrappers
- `scripts/cli_wrapper.sh` - Shell script that starts server, runs CLI client, handles cleanup
- `scripts/test-wrapper.sh` - Test automation script for integration testing
- `scripts/run_all_test_cases.sh` - Bulk test case execution script

### Cursor Rules Files
- `.cursor/rules/testcase_improvement_workflow.mdc` - Comprehensive workflow for analyzing and improving test cases
- `.cursor/rules/transcript_eval.mdc` - Guidelines for evaluating transcripts and generating reports

### Key Functions/Classes
- `MCPTestRunner.run_test_case()` in `cli/src/client.py:93` - Main test execution logic
- `main()` in `cli/src/main.py:72` - CLI command entry point with argument parsing
- CLI wrapper script functionality for server management and process orchestration

### Integration Points
- The new module needs to call `claude` CLI with specific prompt templates
- Must integrate with existing `cli_wrapper.sh` script for test execution
- Should follow similar argument parsing and configuration patterns
- Needs to handle file path resolution relative to project root

## Implementation Tasks
- [x] Create new CLI module directory structure (`testcase-workflow-cli/`)
- [x] Set up project configuration (`pyproject.toml`) with required dependencies
- [x] Implement main CLI application with click-based argument parsing
- [x] Add workflow orchestration class to manage the three-step process:
  - Step 1: Execute `claude -p 'improve @{testcase} using @.cursor/rules/testcase_improvement_workflow.mdc' --dangerously-skip-permissions`
  - Step 2: Execute `./scripts/cli_wrapper.sh -s {testcase}`
  - Step 3: Execute `claude -p 'eval @{transcript} using @.cursor/rules/transcript_eval.mdc' --dangerously-skip-permissions`
- [x] Add proper error handling for each step and subprocess execution
- [x] Create shell script wrapper in `/scripts` for easy execution
- [x] Add file path validation and resolution logic
- [x] Implement logging and status reporting for each workflow step
- [x] Add configuration management for Claude CLI paths and options
- [x] Create README documentation for the new module
- [x] Test the complete workflow with sample test cases 