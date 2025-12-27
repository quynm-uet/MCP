# Feature: Fix Schedule_Service_Change Tool Inconsistencies

**Status:** Developing

## Requirements
* Fix schema inconsistencies between tool definition and test cases for Schedule_Service_Change tool
* Standardize billing_preview structure across all test cases
* Fix null schedule_id values in test cases TC-064 and TC-033
* Ensure TC-029 matches expected schema or update catalog appropriately
* Maintain backward compatibility and preserve business logic
* Follow backward fixes approach (tool definitions → test cases)
* Validate all changes across critical locations

## Relevant Source Code

### Core Files
- `external_teleco_agent/test_cases/tools/tool_catalog.tsv:15` - Tool schema definition (source of truth)
- `external_teleco_agent/test_cases/tools/Schedule_Service_Change.json` - Tool test case input/output pairs
- `external_teleco_agent/test_cases/tools/Schedule_Service_Change_inconsistencies.md` - Detailed inconsistency analysis

### Tool Definition (Source of Truth)
From tool_catalog.tsv line 15:
- **Input Schema**: `{"account_id": "string", "change_type": "string", "effective_date": "date", "services": "array"}`
- **Output Schema**: `{"schedule_id": "string", "confirmation": "string", "reminder_set": "boolean", "billing_preview": "object"}`

### Major Inconsistencies Found

#### TC-029 (Military Suspension) - Complete Schema Mismatch
- **Input Issue**: Uses different parameters (`action`, `service_id`) instead of catalog schema
- **Output Issue**: Uses different response structure (`confirmation_id`, `status`, `billing_impact`) instead of catalog schema
- **Location**: `external_teleco_agent/test_cases/TC-029.json:125-150` and tool interactions

#### TC-064 (Delete Usage Records) - Null Values
- **Issue**: `schedule_id` is `null` instead of required string
- **Location**: `external_teleco_agent/test_cases/TC-064.json:95-120` and tool interactions

#### TC-033 (Network Notification) - Null billing_preview
- **Issue**: `billing_preview` is `null` instead of required object
- **Location**: Referenced in Schedule_Service_Change.json

#### Billing Preview Structure Variations
Multiple inconsistent structures across 14 test cases:
- TC-031: `current_month`/`next_month` objects
- TC-060: `suspension_period`/`charge`/`note` fields
- TC-063: `documents` array
- TC-055: `billing_period`/`charges_suspended`/`estimated_savings` 
- Others: Empty objects `{}` or `null`

### Test Case Files Requiring Updates
- `external_teleco_agent/test_cases/TC-029.json` - Complete restructure needed
- `external_teleco_agent/test_cases/TC-064.json` - Fix null schedule_id
- `external_teleco_agent/test_cases/TC-033.json` - Fix null billing_preview
- All test cases with Schedule_Service_Change tool interactions (14 total)
- `external_teleco_agent/test_cases/tools/Schedule_Service_Change.json` - All 14 test entries

## Implementation Tasks
- [x] Analyze tool catalog and tool definition files for Schedule_Service_Change
- [x] Review all 14 test cases mentioned in the inconsistencies report
- [x] Fix TC-029 input/output schema to match catalog or update catalog
- [ ] Standardize billing_preview structure across all test cases
- [x] Fix null schedule_id values in TC-064 and TC-033
- [ ] Ensure services field consistency (strings vs objects)
- [x] Update all critical locations per inconsistencies fix rules
- [x] Add flexible date matching for Schedule_Service_Change tool
- [x] Validate schema consistency across all updated files
- [ ] Run integration tests to ensure no breaking changes 