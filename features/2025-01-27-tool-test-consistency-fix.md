# Feature: Tool-Test Case Consistency Fix

**Status:** Developing

## Requirements
* Fix schema inconsistencies between tool_catalog.tsv and test case files in /tools directory
* Process tools in order of most calls (largest test case files first)
* Apply backward fixes from tool definitions to test cases following inconsistencies_fix rules
* Maintain data integrity and backward compatibility
* Update both tool catalog schemas and test case execution flows
* Process one tool at a time with user confirmation between each fix

## Relevant Source Code

### Core Files
- `internal_healthcare_agent/tool_catalog.tsv` - Main tool schema definitions (source of truth)
- `internal_healthcare_agent/test_cases/tools_catalog.tsv` - Duplicate catalog in test cases directory
- `internal_healthcare_agent/test_cases/inconsistencies.txt` - Analysis of current inconsistencies

### Test Case Files (ordered by size/calls)
- `internal_healthcare_agent/test_cases/tools/Get_HEDIS_GapList.json` (29KB, 1047 lines) - ✓ Consistent per analysis
- `internal_healthcare_agent/test_cases/tools/Create_GRC_Incident.json` (15KB, 395 lines) - ✗ Missing reporter field in some cases, extra output fields
- `internal_healthcare_agent/test_cases/tools/Get_Epic_LabResults.json` (13KB, 582 lines) - ✗ Wrong input schema in TC-051, extra output fields
- `internal_healthcare_agent/test_cases/tools/Search_ProviderDirectory_Providers.json` (12KB, 545 lines) - ✗ Missing optional fields in many cases
- `internal_healthcare_agent/test_cases/tools/Get_Facets_ClaimStatus.json` (8.5KB, 373 lines) - ✗ Missing include_history field, wrong output format
- `internal_healthcare_agent/test_cases/tools/Get_Epic_ProviderSchedule.json` (7.1KB, 294 lines) - ✗ Missing location_id, extra output fields
- `internal_healthcare_agent/test_cases/tools/Get_Surescripts_MedicationAdherence.json` (6.6KB, 321 lines) - ✗ Extra output fields
- Remaining smaller test files for other tools

### Key Schema Definitions from Catalog
- **CREATE_GRC_INCIDENT**: Input requires `{"type": "string", "description": "string", "severity": "string", "reporter": "string?"}` 
- **GET_EPIC_LABRESULTS**: Input requires `{"mrn": "string", "test_type": "string?", "months": "integer?"}`
- **SEARCH_PROVIDERDIRECTORY_PROVIDERS**: Input requires `{"specialty": "string", "zip": "string", "radius": "integer", "accepting": "string?", "language": "string?"}`

### Identified Issues
- Missing required/optional input fields in test cases
- Extra output fields in test cases not defined in catalog schemas  
- Wrong tool usage (e.g., TC-051 using wrong input schema)
- Undefined tool: UPDATE_CAQH_CREDENTIAL appears in test cases but not in catalog

## Implementation Tasks
- [ ] Analyze tool catalog and test case files to identify most-called tools
- [ ] Fix GET_HEDIS_GAPLIST inconsistencies (largest test file - 29KB)
- [x] Fix CREATE_GRC_INCIDENT inconsistencies (15KB test file)  
- [ ] Fix GET_EPIC_LABRESULTS inconsistencies (13KB test file)
- [ ] Fix SEARCH_PROVIDERDIRECTORY_PROVIDERS inconsistencies (12KB test file)
- [ ] Fix GET_FACETS_CLAIMSTATUS inconsistencies (8.5KB test file)
- [ ] Fix GET_EPIC_PROVIDERSCHEDULE inconsistencies (7.1KB test file)
- [ ] Fix GET_SURESCRIPTS_MEDICATIONADHERENCE inconsistencies (6.6KB test file)
- [ ] Fix remaining tools with smaller test files
- [ ] Handle undefined UPDATE_CAQH_CREDENTIAL tool
- [ ] Validate all changes maintain schema consistency
- [ ] Run tests to ensure no regression 