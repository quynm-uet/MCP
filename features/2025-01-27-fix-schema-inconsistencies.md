# Feature: Fix Schema Inconsistencies Between Tool Catalog and Test Cases

**Status:** Code Analysis Complete

## Requirements
* Fix all inconsistencies identified in the analysis between `tool_catalog.tsv` schemas and test case files
* Ensure all test cases have complete required input fields 
* Update tool catalog to include additional output fields found in legitimate test cases
* Standardize output formats (especially for time/duration fields)
* Remove or properly define undefined tools (UPDATE_CAQH_CREDENTIAL)
* Fix incorrect tool usage in test cases (e.g., TC-051 using drug interaction tool for medication adherence)
* Maintain backward compatibility where possible
* Ensure all tools have consistent and complete schema definitions

## Relevant Source Code

### Core Files
- `internal_healthcare_agent/tool_catalog.tsv` - Master tool schema definitions with input/output JSON schemas
- `internal_healthcare_agent/test_cases/inconsistencies.txt` - Detailed analysis of 283 identified inconsistencies across 16 tools
- `internal_healthcare_agent/test_cases/TC-*.json` - Individual test case files with tool interactions and expected responses
- `internal_healthcare_agent/test_cases/tools/*.json` - Tool-specific test case aggregations

### Key Schema Inconsistencies Identified

**Input Field Issues (Missing Required/Optional Fields):**
- `GET_EPIC_PROVIDERSCHEDULE`: TC-009 missing optional "location_id" field
- `CREATE_FACETS_AUTHORIZATION`: TC-003 missing "cpt", TC-008 missing "sessions"
- `GET_FACETS_CLAIMSTATUS`: TC-006 missing optional "include_history"  
- `SEARCH_PROVIDERDIRECTORY_PROVIDERS`: Multiple TCs missing "accepting" and "language" fields
- `GET_AUTHUB_AUTHORIZATION`: Multiple TCs missing optional "include_clinical"
- `CREATE_GRC_INCIDENT`: TC-010, TC-054 missing optional "reporter"
- `GET_FORMULARY_COVERAGE`: TC-097 missing optional "strength"

**Output Schema Inconsistencies (Additional Fields in Test Cases):**
- `GET_EPIC_PROVIDERSCHEDULE`: patient_name, room, procedure_name, provider_id not in catalog
- `GET_EPIC_LABRESULTS`: status, mrn fields not in catalog  
- `GET_SURESCRIPTS_MEDICATIONADHERENCE`: adherence_status, total_days, days_covered, reason not in catalog
- `UPDATE_EPIC_CAREPLAN`: alert_settings, next_appointment, provider_name not in catalog
- `GET_FORMULARY_COVERAGE`: Multiple additional fields (deductible_applies, pa_criteria, quantity_limit, etc.)
- `GET_GENESYS_CALLMETRICS`: Time format inconsistencies ("00:01:45" vs duration format)

**Tool Definition Issues:**
- `UPDATE_CAQH_CREDENTIAL`: Used in TC-066, TC-056 but NOT DEFINED in catalog (vs UPDATE_CAQH_CREDENTIALS which is defined)
- `CHECK_FIRSTDATABANK_INTERACTIONS`: TC-051 uses wrong input schema (medication adherence params instead of drug interaction params)

### Critical Files for Implementation
- `internal_healthcare_agent/tool_catalog.tsv:1-17` - All tool schema definitions need updating
- `internal_healthcare_agent/test_cases/TC-009.json` - Provider schedule location_id fix
- `internal_healthcare_agent/test_cases/TC-051.json` - Wrong tool usage, needs correction
- `internal_healthcare_agent/test_cases/TC-063.json` - Time format standardization
- `internal_healthcare_agent/test_cases/TC-026.json` - Formulary coverage additional fields  
- `internal_healthcare_agent/test_cases/TC-066.json` - Undefined tool usage
- `internal_healthcare_agent/test_cases/tools/Update_CAQH_Credential.json` - Undefined tool file to resolve

## Implementation Tasks
- [ ] Analyze current tool_catalog.tsv structure and format
- [ ] Examine test case files in /tools directory to understand current state  
- [ ] Fix missing required input fields in test cases
- [ ] Update tool catalog schemas to include legitimate additional output fields
- [ ] Standardize time/duration output formats across all test cases
- [ ] Resolve undefined tool (UPDATE_CAQH_CREDENTIAL) - either define or remove
- [ ] Fix incorrect tool usage in problematic test cases
- [ ] Validate all changes maintain schema consistency
- [ ] Run tests to ensure no regressions
- [ ] Update any related documentation 