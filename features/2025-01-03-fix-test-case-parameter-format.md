# Feature: Fix Test Case Parameter Format Validation Errors

**Status:** Developing

## Requirements
* Fix parameter validation errors in external_healthcare2_agent test cases where parameters are stored as JSON strings instead of proper dictionary objects
* Identify all test cases with malformed parameter format (TC-106 onwards showing validation errors)
* Convert JSON string parameters to proper JSON object format in test case files
* Ensure MCP client receives dictionary objects instead of strings for tool parameters
* Validate fix works by running integration tests again
* Consider creating a validation script to prevent future similar issues

## Relevant Source Code

### Core Files
- `external_healthcare2_agent/tests/test_integration.py` - Integration test runner that processes test case parameters
- `external_healthcare2_agent/src/utils.py` - TestCaseLoader class that loads and indexes test case data

### Test Case Structure Analysis
**Correct Format (TC-001, TC-092, etc.):**
```json
"parameters": {
  "member_id": "M0248511",
  "claim_id": "CLM-2024-78432"
}
```

**Incorrect Format (TC-106+):**
```json
"parameters": "{\"member_id\": \"M0248511\", \"claim_id\": \"CLM-2024-78432\"}"
```

### Affected Test Case Files (17 total)
- TC-106, TC-107, TC-108, TC-109, TC-110, TC-111, TC-112, TC-113, TC-114, TC-115, TC-116, TC-118, TC-119, TC-122, TC-123, TC-124, TC-125

### Key Functions/Classes
- `execute_tool_interaction()` in `test_integration.py:126` - Executes tool calls with parameters
- `TestCaseLoader._index_tool_responses()` in `utils.py:130` - Processes tool interaction parameters
- `session.call_tool(tool_name, parameters)` in `test_integration.py:134` - MCP client call expecting dict object

## Implementation Tasks
- [x] Analyze test case file structure and parameter format requirements
- [x] Identify all test case files with JSON string parameters instead of objects
- [x] Create script or method to convert malformed parameters to proper format
- [x] Apply fixes to all affected test case files
- [x] Run integration tests to validate fixes
- [x] Consider adding validation to prevent future parameter format issues

## Results

### ✅ SUCCESS! Parameter Format Issues Resolved

**Before Fix:**
- ❌ 70 failed tests (25.5% success rate)
- Tests failing with "Input should be a valid dictionary" validation errors
- Parameters stored as JSON strings instead of dictionary objects

**After Fix:**
- ✅ 80 passed tests (85.1% success rate) 
- ❌ 14 failed tests (different issues - data structure mismatches)
- **56 tests fixed** by resolving parameter validation errors
- All affected test cases (TC-106 through TC-125) now process parameters correctly

**Key Achievement:**
Eliminated all parameter validation errors by converting JSON string parameters to proper dictionary objects in 17 test case files. The MCP client now receives dictionary objects as expected, resolving the core issue identified in Problem 1.

**Validation Script Created:**
- `fix_test_case_parameters.py` - Automated script to detect and fix parameter format issues
- Successfully processed all 17 affected test case files
- Can be reused for future parameter format validation 