# Feature: Fix `Check_Device_Protection` Schema Inconsistencies

**Status:** Finalized

## Requirements
*   Standardize the input schema for the `Check_Device_Protection` tool across all test cases.
*   The `damage_type` field must be present in the input parameters for all `Check_Device_Protection` tool calls within test cases.
*   For test cases where `damage_type` is not applicable, it should be set to `null`.
*   Update `TC-031.json` and `TC-081.json` to include `"damage_type": null`.
*   Add the complete and correct tool definition for `Check_Device_Protection` to `external_teleco_agent/src/app.py`.

## Relevant Source Code

### Core Files
*   `external_teleco_agent/src/app.py`: The main application file where tool definitions are stored. The new tool definition needs to be added here.
*   `external_teleco_agent/test_cases/TC-031.json`: Test case file that needs to be updated to include the `damage_type` field.
*   `external_teleco_agent/test_cases/TC-081.json`: Test case file that needs to be updated to include the `damage_type` field.

### Guideline Files
*   `external_teleco_agent/test_cases/tools/Check_Device_Protection-inconsistencies.md`: Document outlining the inconsistencies to be fixed.
*   `features/2025-01-04-fix-check-device-protection-schema-inconsistencies.md`: This feature plan.

## Implementation Tasks
- [x] Create this feature plan file.
- [x] Add the `Check_Device_Protection` tool definition to `external_teleco_agent/src/app.py`.
- [x] Update `external_teleco_agent/test_cases/TC-031.json` to include `"damage_type": null`.
- [x] Update `external_teleco_agent/test_cases/TC-081.json` to include `"damage_type": null`.
- [x] Get user confirmation on the plan.
- [x] Implement the changes.
- [x] Mark tasks as complete.
- [x] Run tests to verify the fix.
- [x] Finalize the feature. 