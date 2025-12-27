# Feature: Add Interactive Flag to CLI Wrapper

**Status:** Complete

## Requirements
* Add `-i` flag to `cli_wrapper.sh` script to enable interactive mode
* When `-i` flag is set, users should be able to provide real-time input/responses during CLI execution
* Change argument parsing to use `--model` flag instead of positional argument for model
* Support single positional argument for test case path
* Maintain backward compatibility with existing functionality
* Pass the interactive flag through to the underlying CLI MCP client
* Update usage documentation and help text to include the new flag format

## Relevant Source Code

### Core Files
- `scripts/cli_wrapper.sh` - Main wrapper script that needs the `-i` flag added
- `cli/src/main.py` - CLI application entry point with argument parsing using Click
- `cli/src/client.py` - Main test runner that orchestrates LLM and MCP interactions

### Current Argument Flow
- `cli_wrapper.sh` parses arguments and passes them to `uv run cli_mcp_client`
- `cli/src/main.py` uses Click for argument parsing with options like `--verbose`, `--model`, etc.
- The CLI currently runs automated test cases without user interaction

### Key Implementation Points
- `cli_wrapper.sh:62-66` - Argument processing and extraction of additional args
- `cli_wrapper.sh:125-132` - CLI command construction and execution 
- `cli/src/main.py:58` - Click option definitions where new `--interactive` flag should be added
- `cli/src/client.py:_run_conversation()` - Conversation loop that would need interactive input handling

## Implementation Tasks
- [x] Rewrite argument parsing in `cli_wrapper.sh` to support proper flag-based approach
- [x] Add `-i`/`--interactive` flag parsing with proper `--model` flag support
- [x] Update usage/help documentation with new command format and examples
- [x] Add `--interactive` flag to Click options in `cli/src/main.py`
- [x] Update Config class in `cli/src/config.py` to include interactive field
- [x] Pass interactive flag through CLI command construction properly
- [x] Modify conversation loop in `cli/src/client.py` to support interactive input when flag is set
- [ ] Ask user to test interactive mode functionality (requires manual testing with user input)
- [x] Test backward compatibility (ensure non-interactive mode still works) 