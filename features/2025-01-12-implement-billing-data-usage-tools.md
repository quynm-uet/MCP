# Feature: Implement Billing and Data Usage Tools for External Teleco Agent

**Status:** Developing

## Requirements
* Implement `Get_Billing_CurrentInvoice` tool to retrieve current billing information
* Implement `Query_Usage_DataMetrics` tool to retrieve data usage metrics
* Tools should support the test case TC-001 scenario with account_id='ACME001'
* Integrate with existing test case-driven data management approach
* Ensure proper JSON schema validation for tool parameters
* Maintain compatibility with existing authentication middleware

## Relevant Source Code

### Core Files
- `external_teleco_agent/src/app.py` - Main FastAPI application where tools are defined and handled
- `external_teleco_agent/src/utils.py` - Contains TestCaseLoader and TestCaseResponseProvider classes

### Tool Data Files (Already Exist!)
- `external_teleco_agent/test_cases/tools/Get_Billing_CurrentInvoice.json` - Contains 15 test scenarios with billing data
- `external_teleco_agent/test_cases/tools/Query_Usage_DataMetrics.json` - Contains 8 test scenarios with usage data  

### Test Case Files
- `external_teleco_agent/test_cases/TC-001.json` - The failing test case that expects both tools to work

### Key Functions/Classes
- `list_tools()` in `app.py:68` - Needs to include both missing tools in the returned list
- `call_tool()` in `app.py:48` - Already handles tool calls via TestCaseResponseProvider (no changes needed)
- `TestCaseLoader` in `utils.py:28` - Already loads tool responses from JSON files
- `TestCaseResponseProvider` in `utils.py:97` - Already provides responses based on parameter matching

### Current System Architecture
The external_teleco_agent uses a different approach than the example-mock-tools-server:
- Tool responses are predefined in JSON files under `test_cases/tools/`
- The system automatically loads and indexes these responses
- Tools only need to be declared in `list_tools()` - the response logic is handled automatically
- No custom storage or data models needed - everything is driven by test case data

## Implementation Tasks
- [x] Add `Get_Billing_CurrentInvoice` tool definition to list_tools() function with proper JSON schema
- [x] Add `Query_Usage_DataMetrics` tool definition to list_tools() function with proper JSON schema
- [x] Verify TC-001.json test case data matches expected tool responses (already confirmed)
- [ ] Test with CLI test runner to validate functionality
- [ ] Run integration tests to verify end-to-end functionality

## Notes
- Tool data files and response logic already exist - only need to declare tools in app.py
- No additional storage or data models needed
- The TestCaseResponseProvider will automatically handle tool calls and return appropriate responses 