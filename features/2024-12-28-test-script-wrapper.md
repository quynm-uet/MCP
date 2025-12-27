# Feature: Test Script Wrapper

**Status:** Complete

## Requirements
* Create a script wrapper that can run server and tests for a given directory
* Accept directory name as parameter (e.g., `example-mock-tools-server`)
* Run server using `uv run main` from the specified directory
* Run tests using `uv run python tests/test_integration.py` from the specified directory
* Properly shut down server after tests complete
* Handle error cases and cleanup
* Place script in `scripts/` folder at project root
* Make script executable and user-friendly
* **ADDITIONAL:** Create `run-wrapper.sh` script that just runs the server (without tests)
* Use bash scripts as requested by user

## Relevant Source Code

### Core Files
- `example-mock-tools-server/src/main.py` - Contains the main server entry point using uvicorn
- `example-mock-tools-server/tests/test_integration.py` - Integration tests that connect to the server
- `example-mock-tools-server/pyproject.toml` - Project configuration with scripts section
- `example-mock-tools-server/README.md` - Documentation showing how to run server and tests

### Key Findings
- Server can be started with `uv run main` (uses entry point from pyproject.toml)
- Tests are run with `uv run python tests/test_integration.py`
- Server runs on port 8080 by default (configurable via command line)
- Tests expect server to be running before execution
- Tests require JWT_API_TOKEN environment variable
- Server uses uvicorn and can be shut down with process termination

### Key Functions/Classes
- `main()` in `example-mock-tools-server/src/main.py:9` - Server startup function
- `run_all_tests()` in `example-mock-tools-server/tests/test_integration.py:121` - Main test execution function
- Uses process-based server management approach needed for script

## Implementation Tasks
- [x] Analyze existing server and test structure
- [x] Create scripts directory if it doesn't exist
- [x] Design script interface and parameters
- [x] Implement server startup logic
- [x] Implement test execution logic
- [x] Implement server shutdown logic
- [x] Add error handling and cleanup
- [x] Make script executable
- [x] Test script functionality
- [x] Create run-wrapper.sh script for server-only execution
- [x] Validate both scripts work correctly

## Final Implementation

### Created Scripts:
1. **`scripts/test-wrapper.sh`** - Runs server, executes tests, then shuts down server
2. **`scripts/run-wrapper.sh`** - Runs server only (until interrupted)

### Usage Examples:
```bash
# Run full test suite (server + tests + cleanup)
./scripts/test-wrapper.sh example-mock-tools-server

# Run server only (Ctrl+C to stop)
./scripts/run-wrapper.sh example-mock-tools-server
```

### Features:
- ✅ Colored output with emojis for better UX
- ✅ Comprehensive error handling and validation
- ✅ Automatic server process cleanup
- ✅ Health check waiting (30 second timeout)
- ✅ Cross-platform compatibility
- ✅ Proper exit codes
- ✅ Detailed status reporting

### Test Results:
- Successfully tested with `example-mock-tools-server`
- All integration tests passed (2/2)
- Server startup/shutdown works correctly
- Error handling validated for invalid directories 