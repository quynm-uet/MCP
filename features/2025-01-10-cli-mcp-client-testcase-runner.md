# Feature: CLI MCP Client Test Case Runner

**Status:** Complete

## Requirements
* Create a CLI tool as a separate project in `cli/` directory with its own pyproject.toml
* Load test cases from JSON files (like TC-001.json) and extract user_prompt
* Support both Anthropic (Claude) and OpenAI (GPT) models via API
* Connect to MCP mock servers to provide tools to the LLM (server started separately)
* Execute user_prompt from test cases with the selected LLM model
* Print conversation transcript showing LLM responses and tool calls
* Handle authentication with JWT tokens for MCP server connection
* Allow model selection via command line arguments
* Use uv for dependency management and execution
* Assume MCP server is already running (use `scripts/run-wrapper.sh` for testing)

## Relevant Source Code

### Core Files
- `external_teleco_agent/tests/test_integration.py` - Existing MCP integration test framework
- `external_teleco_agent/src/utils.py` - TestCaseLoader and TestCaseResponseProvider classes
- `external_teleco_agent/test_cases/TC-001.json` - Example test case format
- `external_teleco_agent/pyproject.toml` - Project dependencies including MCP client

### Related Components/Modules
- `mcp.ClientSession` - MCP client session management
- `mcp.client.streamable_http.streamablehttp_client` - HTTP client for MCP connections
- `common/group_tools.py` - Test case processing utilities
- `scripts/test-wrapper.sh` - Existing test wrapper script pattern
- `scripts/run-wrapper.sh` - Server startup script for testing (separate from CLI tool)

### Key Functions/Classes
- `TestCaseLoader` in `external_teleco_agent/src/utils.py:25` - Loads and indexes test cases from JSON
- `TestCaseResponseProvider` in `external_teleco_agent/src/utils.py:100` - Provides expected responses for validation
- `load_test_cases()` in `external_teleco_agent/tests/test_integration.py:19` - Test case loading pattern
- `run_test_case()` in `external_teleco_agent/tests/test_integration.py:69` - Individual test execution
- `streamablehttp_client()` context manager - Establishes MCP connection with authentication

## Implementation Tasks
- [x] Create separate `cli/` directory with its own pyproject.toml for uv
- [x] Create CLI interface with argument parsing (model selection, test case selection)
- [x] Implement Anthropic API client integration
- [x] Implement OpenAI API client integration  
- [x] Create MCP client wrapper for tool interactions
- [x] Build test case loader and parser (extract user_prompt)
- [x] Implement conversation engine that connects LLM to MCP tools
- [x] Create transcript formatter and printer
- [x] Handle authentication for MCP server connection
- [x] Add configuration management for API keys (Anthropic/OpenAI)
- [x] Add error handling and graceful failure modes
- [x] Create README and usage documentation 