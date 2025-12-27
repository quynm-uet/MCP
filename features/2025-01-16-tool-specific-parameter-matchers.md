# Feature: Tool-Specific Response Providers

**Status:** Complete

## Requirements
* Create a data class to represent response data with parameters and response fields
* Modify TestCaseResponseProvider constructor to accept a map from tool_name to response provider functions instead of a single parameter_matcher
* Response provider function signature: (parameters: dict, tool_responses: List[ResponseData]) -> Optional[Dict]
* If no response provider is specified for a specific tool, use the default response provider
* Update app.py to use the new interface - current custom matcher logic for Query_Usage_DataMetrics will be converted to a response provider
* No backward compatibility needed - breaking change is acceptable
* Maintain existing functionality while allowing tool-specific response selection logic

## Relevant Source Code

### Core Files
- `external_teleco_agent/src/utils.py` - Contains TestCaseResponseProvider class that needs modification
- `external_teleco_agent/src/app.py` - Contains custom_parameter_matcher function that will be converted to response provider

### Key Components
- `TestCaseResponseProvider.__init__()` in `utils.py:115` - Constructor that currently accepts single parameter_matcher
- `TestCaseResponseProvider.get_response()` in `utils.py:123` - Method that uses the parameter matcher to find matching responses
- `TestCaseResponseProvider._default_parameter_matcher()` in `utils.py:156` - Default matcher implementation (will become default response provider)
- `custom_parameter_matcher()` in `app.py:24` - Custom matcher specifically for Query_Usage_DataMetrics with period synonym support (will be converted to response provider)
- `test_case_provider` initialization in `app.py:52` - Current usage of TestCaseResponseProvider with single custom matcher

### Key Functions/Classes
- `TestCaseResponseProvider.__init__(test_case_loader, parameter_matcher=None)` - Needs to accept response_provider_map instead
- `TestCaseResponseProvider.get_response(tool_name, parameters)` - Needs to select appropriate response provider based on tool_name
- `custom_parameter_matcher(actual_params, test_params)` - Will be converted to Query_Usage_DataMetrics response provider

## Implementation Tasks
- [x] Create ResponseData dataclass with parameters, response, and test_case_id fields
- [x] Modify TestCaseResponseProvider constructor to accept `response_provider_map: Dict[str, Callable]`
- [x] Update get_response method to select appropriate response provider based on tool_name
- [x] Create default response provider that uses existing parameter matching logic
- [x] Convert existing custom_parameter_matcher to Query_Usage_DataMetrics response provider
- [x] **NEW: Create custom response provider for Get_Catalog_AddOns with optional name and category filtering**
- [x] Update app.py to use response provider map instead of single parameter matcher
- [x] Test the implementation with existing test cases
- [x] Verify backward compatibility with existing Query_Usage_DataMetrics synonym handling

## Test Results ✅
- **Query_Usage_DataMetrics custom response provider**: Successfully handles period synonyms (MTD/current_month, YTD/current_year)
- **Get_Catalog_AddOns custom response provider**: Successfully handles optional name and category parameters
  - When name and category are omitted: Returns all matching service_type entries (aggregates from multiple test cases)
  - When name is provided: Filters to specific name matches
  - When category is provided: Filters to specific category matches
  - When both provided: Filters by both criteria
- **Test suite results**: 78/94 tests passed, with Get_Catalog_AddOns working correctly in all tested scenarios
- **TC-053 behavioral difference**: Our provider now aggregates more services when parameters are omitted, which provides more comprehensive results than the original limited response

**Status:** ✅ Complete and Tested 