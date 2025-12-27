# Feature: Standardize Query_Usage_DataMetrics Parameters

**Status:** Developing

## Requirements
* Fix parameter mismatch between expected parameter ('MTD') and agent usage ('current_month') for Query_Usage_DataMetrics tool
* Standardize period parameter values to accept both 'MTD' and 'current_month' as valid inputs
* Ensure test case TC-001 passes with either parameter format
* Update tool descriptions and parameter validation logic
* Maintain backward compatibility with existing parameter formats

## Relevant Source Code

### Core Files
- `external_teleco_agent/src/utils.py` - Contains TestCaseResponseProvider class with parameter matching logic
- `external_teleco_agent/src/app.py` - Contains Query_Usage_DataMetrics tool definition and description
- `external_teleco_agent/test_cases/TC-001.json` - Test case expecting 'MTD' parameter
- `external_teleco_agent/test_cases/tools/Query_Usage_DataMetrics.json` - Tool-specific response data

### Related Components/Modules
- `TestCaseResponseProvider._parameters_match()` in `utils.py:155` - Exact parameter matching logic that needs to accept synonyms
- `Query_Usage_DataMetrics` tool definition in `app.py:116` - Tool description that should document accepted parameter values

### Key Functions/Classes
- `TestCaseResponseProvider.get_response()` in `utils.py:106` - Method that calls parameter matching and needs to handle synonyms
- `_parameters_match()` in `utils.py:155` - Core matching logic that currently only does exact matches
- Tool definition period parameter description in `app.py:132` - Currently lists "'MTD', 'YTD', 'current_month'" but matching fails for synonyms

## Implementation Tasks
- [x] Analyze Query_Usage_DataMetrics tool implementation in external_teleco_agent
- [x] Review TC-001.json test case parameter definitions
- [x] Update parameter validation logic to accept both 'MTD' and 'current_month'
- [x] Update tool descriptions with accepted parameter synonyms
- [x] Refactor parameter matching logic to be configurable via lambda/function in app.py
- [ ] Test parameter matching with both formats
- [ ] Verify TC-001 test case passes with the fix 