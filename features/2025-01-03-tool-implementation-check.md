# Feature: Tool Implementation Check in Workflow

**Status:** Finalized

## Requirements
* Modify `workflow.py` to check if all required tools are implemented before running the workflow
* A tool is considered implemented if either `{toolname}_inconsistencies.md` or `{toolname}-implementation.json` exists
* If not all tools are implemented, automatically run `tool_implementer.py` for missing tools
* Add parameter to `testcase-workflow.sh` to enable/disable this feature
* Extract required tools from test case files using the `tools_sequence` field
* Handle both single test case and range workflows

## Relevant Source Code

### Core Files
- `testcase-workflow-cli/src/workflow.py` - Main workflow orchestration class, contains `TestCaseWorkflow` class with `run_workflow()` method
- `testcase-workflow-cli/src/tool_implementer.py` - Tool implementation orchestration using Claude
- `testcase-workflow-cli/src/config.py` - Configuration management with `Config` class for CLI settings
- `testcase-workflow-cli/src/main.py` - Main entry point with command line parsing using Click
- `scripts/testcase-workflow.sh` - Shell wrapper script that needs new parameter

### Related Components/Modules
- `external_healthcare2_agent/tools/` - Contains tool JSON definitions and implementation files
- `external_healthcare2_agent/src/app.py` - Contains tool implementations in `get_all_tools()` function
- Test case files contain `execution_flow.tools_sequence` field with required tools

### Key Functions/Classes
- `TestCaseWorkflow.run_workflow()` in `workflow.py:65` - Main workflow entry point
- `ToolImplementer.implement_tool()` in `tool_implementer.py:39` - Tool implementation logic  
- `Config` class in `config.py:11` - Configuration management
- Tool detection patterns:
  - `{toolname}-implementation.json` files indicate implemented tools
  - `{toolname}_inconsistencies.md` files indicate implemented tools
- Tool extraction from test cases via `execution_flow.tools_sequence` field

## Implementation Tasks
- [x] Analyze existing workflow.py structure and understand how tools are identified
- [x] Create function to extract tools_sequence from test case JSON files
- [x] Create function to check if a tool is implemented (check for inconsistencies or implementation files)
- [x] Integrate tool implementation checking into the workflow process
- [x] Add command-line parameter to testcase-workflow.sh
- [x] Update workflow to run tool_implementer.py for missing tools
- [x] Test with sample test cases to ensure proper functionality
- [x] Update documentation and help text

## Implementation Summary

Successfully implemented tool implementation checking in the workflow with the following features:

### Core Functionality
- **Tool Detection**: Automatically extracts required tools from test case `execution_flow.tools_sequence` field
- **Implementation Check**: A tool is considered implemented if either:
  - `{toolname}-implementation.json` exists in agent's `tools/` directory, OR
  - `{toolname}_inconsistencies.md` exists in agent's `tools/` directory
- **Automatic Implementation**: Missing tools are automatically implemented using `ToolImplementer` class

### Step 0 Integration
- Added new "Step 0: Checking Tool Implementation" before existing workflow steps
- Only runs when `--implement-tools` flag is provided
- Provides detailed reporting of required, implemented, and missing tools
- Continues workflow even if some tools fail to implement (with warnings)

### CLI Enhancements
- **Python CLI**: Added `--implement-tools` flag to `testcase-workflow-cli`
- **Shell Script**: Added `--implement-tools` parameter to `scripts/testcase-workflow.sh`
- **Help Documentation**: Updated help text and examples to include new feature
- **Configuration**: Added `implement_tools` boolean to `Config` class

### Testing Results
- ✅ Tested with TC-005.json containing `Search_Provider_Directory` and `Get_Provider_Details`
- ✅ Correctly identified both tools as already implemented
- ✅ Workflow completed successfully in dry-run mode
- ✅ Both Python CLI and shell script wrapper work correctly

### Usage Examples
```bash
# Single test case with tool implementation
./scripts/testcase-workflow.sh external_healthcare2_agent/test_cases/TC-005.json --implement-tools

# Range with tool implementation
./scripts/testcase-workflow.sh external_healthcare2_agent -f 1 -t 10 --implement-tools --dry-run

# Python CLI direct usage
cd testcase-workflow-cli
uv run testcase_workflow ../external_healthcare2_agent/test_cases/TC-005.json --implement-tools
``` 