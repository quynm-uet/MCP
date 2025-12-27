# Feature: Implement Tool Definition Command

**Status:** Finalized

## Requirements
* Create a new command in testcase-workflow-cli that runs Claude once with a specific prompt
* The command should implement tool definitions (like Get_Claims_EOB.json) in app.py files
* Should select reasonable required input fields for the tool
* Add custom provider with reasonable search and validation based on expected tool usages
* Be flexible but distinguishable enough between test cases
* Add wrapper script in /scripts directory
* Output results to a JSON file for tracking

## Relevant Source Code

### Core Files
- `testcase-workflow-cli/src/main.py` - Main CLI entry point with Click command structure
- `testcase-workflow-cli/src/workflow.py` - Workflow orchestration with Claude execution patterns
- `testcase-workflow-cli/src/config.py` - Configuration management with path validation
- `testcase-workflow-cli/pyproject.toml` - Script registration in `[project.scripts]` section

### Related Components/Modules
- `external_healthcare2_agent/tools/Get_Claims_EOB.json` - Example tool definition with usages and complete test cases
- `external_healthcare2_agent/src/app.py` - Target file where tool definitions are implemented
- `scripts/cli_wrapper.sh` - Example wrapper script pattern for server management
- `testcase-workflow-cli/src/stats_main.py` - Example of additional CLI command registration

### Key Functions/Classes
- `TestCaseWorkflow._execute_command()` in `workflow.py:434` - Command execution with progress tracking
- `TestCaseWorkflow._step1_improve_testcase()` in `workflow.py:170` - Claude prompt construction pattern
- `Config.validate_paths()` in `config.py:44` - Path validation functionality
- `main()` in `main.py:28` - Click command structure and argument parsing

## Claude Prompt Structure

The command will generate a Claude prompt following this pattern:

```
implement @{tool_json_path} definition in @{app_py_path} 
select reasonable required input fields

also add custom provider with reasonable search and validation (see expected usages of tool)

be not very strict, but enough to distinguish tool calls between all test cases
```

### Prompt Components:
- **@{tool_json_path}** - Relative path to tool JSON definition file (e.g., `external_healthcare2_agent/tools/Get_Claims_EOB.json`)
- **@{app_py_path}** - Relative path to target app.py file (e.g., `external_healthcare2_agent/src/app.py`)

### Expected Claude Actions:
1. Parse the tool JSON file to understand the tool structure and expected usages
2. Add the tool definition to the `get_all_tools()` function in app.py
3. Select reasonable required input fields from the tool's input schema
4. Create a custom response provider function that can distinguish between test cases
5. Add the custom provider to the response_provider_map
6. Ensure the implementation is flexible but distinguishable enough for all test case scenarios

## Implementation Tasks
- [x] Create new command module (`implement_main.py`) with Click interface
- [x] Create tool implementer class (`tool_implementer.py`) similar to TestCaseWorkflow
- [x] Add CLI command registration in pyproject.toml
- [x] Implement Claude prompt generation logic with proper path resolution
- [x] Create wrapper script (`scripts/implement-tool.sh`) following cli_wrapper.sh pattern
- [x] Add JSON output functionality for tracking implementation status
- [x] Test the new command with Get_Claims_EOB.json example
- [x] Update documentation and help text

## Implementation Summary

The tool definition implementation command has been successfully implemented with the following components:

### CLI Commands
- **Direct CLI**: `implement_tool <tool-json> [app-py] [options]`
- **Wrapper Script**: `./scripts/implement-tool.sh <tool-json> [app-py] [options]`

### Key Features
- Single Claude execution with structured prompt
- **Automatic app.py path derivation** from tool JSON path (agent/tools/Tool.json → agent/src/app.py)
- Automatic tool definition parsing and implementation
- Custom response provider generation
- JSON status output for tracking
- Proper path resolution and validation
- Comprehensive error handling and progress reporting

### Usage Examples
```bash
# Basic usage with automatic app.py path derivation (RECOMMENDED)
./scripts/implement-tool.sh external_healthcare2_agent/tools/Get_Claims_EOB.json

# Explicit app.py path (if needed)
./scripts/implement-tool.sh external_healthcare2_agent/tools/Get_Claims_EOB.json external_healthcare2_agent/src/app.py

# With verbose output and auto-derivation
./scripts/implement-tool.sh --verbose external_healthcare2_agent/tools/Get_Claims_EOB.json

# Dry run mode for testing
./scripts/implement-tool.sh --dry-run external_healthcare2_agent/tools/Get_Claims_EOB.json

# Direct CLI usage (from testcase-workflow-cli directory)
cd testcase-workflow-cli
uv run implement_tool ../external_healthcare2_agent/tools/Get_Claims_EOB.json
```

### Generated Files
- **Modified**: Target app.py file with new tool definition and custom provider
- **Status JSON**: `{agent}/test_cases/{tool_name}-implementation.json` with execution details

### Claude Prompt Structure
The command generates a Claude prompt that instructs Claude to:
1. Parse the tool JSON definition and understand its structure  
2. Add the tool to `get_all_tools()` function in app.py
3. Select reasonable required input fields
4. Create a custom response provider with appropriate validation
5. Ensure implementation is flexible but distinguishable for test cases 