# Feature: Fix Check_Port_Eligibility Schema Inconsistencies

**Status:** Complete

## Requirements
* Standardize phone number format across all test cases (choose E.164 or national format consistently)
* Standardize carrier identification format (either codes or full names, not mixed)
* Standardize account number format (define acceptable formats and validate)
* Standardize port type values (create enumerated list of valid types)
* Standardize time estimation format (consistent time units and format)
* Standardize carrier codes (establish consistent naming convention)
* Update tool schema definition to enforce these standards
* Update all related test cases to match the standardized formats
* Ensure backward compatibility where possible

## Relevant Source Code

### Core Files
- `external_teleco_agent/src/app.py` - Main FastAPI server with MCP protocol handling and tool registration
- `external_teleco_agent/src/utils.py` - TestCaseLoader and TestCaseResponseProvider classes for handling test case data
- `external_teleco_agent/test_cases/tools/Check_Port_Eligibility.json` - Current tool test case definitions with inconsistencies

### Test Cases with Inconsistencies
- `external_teleco_agent/test_cases/TC-006.json` - Phone: "+15551234567", Carrier: "VZW", Account: "8429135721"
- `external_teleco_agent/test_cases/TC-083.json` - Phone: "+15551230099", Carrier: "ACME Mobile", Account: "ACME-ACC-785412"  
- `external_teleco_agent/test_cases/TC-078.json` - Phone: "5551234567", Carrier: "Verizon Wireless", Account: "8921357246"

### Key Functions/Classes
- `TestCaseResponseProvider.get_response()` in `utils.py:119` - Matches parameters to return appropriate test case responses
- `TestCaseLoader._index_tool_responses()` in `utils.py:61` - Indexes tool responses from test case JSON files
- `list_tools()` in `app.py:37` - Currently contains placeholder tools; needs dynamic tool loading from test cases
- `call_tool()` in `app.py:27` - Routes tool calls to TestCaseResponseProvider for responses

### Current Implementation Notes
- The server uses a test-case-driven approach where tools are not explicitly defined in code
- Tool responses are loaded from JSON files in `test_cases/tools/` directory
- The current `list_tools()` function has placeholder tools and doesn't reflect actual available tools
- Tool schemas need to be dynamically generated from test case data or explicitly defined

## Implementation Tasks
- [x] Analyze existing Check_Port_Eligibility tool implementation
- [x] Analyze all test cases with inconsistencies (TC-006, TC-083, TC-078)
- [x] Define standardized schema formats for all inconsistent fields
- [x] Update tool schema definition in the mock server
- [x] Update tool implementation logic to enforce standards
- [x] Update all affected test cases to use standardized formats
- [x] Add input validation for all standardized fields
- [x] Test the updated tool with all test cases
- [x] Verify no regression in functionality 