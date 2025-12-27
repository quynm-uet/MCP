# Feature: Fix External Teleco Query_Store_Locations Data Conflicts

**Status:** Phase 1 Complete - Ready for Tool File Regeneration

## Requirements
* Fix 6 failing integration tests for external teleco agent
* Address Query_Store_Locations tool data conflicts that cause incorrect responses
* Ensure proper test case selection when multiple test cases match the same query parameters
* Maintain backwards compatibility with existing working test cases
* Improve debugging and visibility of test case matching logic

## Problem Analysis
The integration tests identified that TC-091 is failing because the Query_Store_Locations tool is returning data from TC-075 instead of TC-091, even though both test cases have matching parameters (area='Ikeja', city='Lagos'). 

**Root Cause:**
- Both TC-075 and TC-091 have matching search criteria for Ikeja, Lagos
- TC-075 returns 1 store (GT-IKJ-MALL-001) while TC-091 expects 3 stores
- The fuzzy matching algorithm is selecting TC-075 over TC-091 due to quality scoring
- The area quality score computation gives both test cases equal weight (1.0), but TC-075 gets selected first

**Current Behavior:**
- TC-091 expects: 3 stores (GT-IKJ-GRA-001, GT-IKJ-ALAUSA-002, GT-IKJ-MARYLAND-003)
- TC-091 gets: 1 store (GT-IKJ-MALL-001) from TC-075

## Relevant Source Code

### Core Files
- `external_teleco_agent/src/app.py` - Contains Query_Store_Locations response provider with fuzzy matching logic
- `external_teleco_agent/test_cases/TC-091.json` - Failing test case expecting 3 stores for Ikeja
- `external_teleco_agent/test_cases/TC-075.json` - Conflicting test case with 1 store for Ikeja
- `external_teleco_agent/test_cases/tools/Query_Store_Locations.json` - Tool-specific test data

### Related Components/Modules
- `external_teleco_agent/tests/test_integration.py` - Integration test runner that detected the failures
- `external_teleco_agent/src/utils.py` - TestCaseResponseProvider with parameter matching logic

### Key Functions/Classes
- `query_store_locations_response_provider()` in `src/app.py:210` - Custom response provider with fuzzy matching
- `fuzzy_address_match()` in `src/app.py` - Address matching algorithm used for area comparison
- Test case selection logic in `src/app.py:279-291` - Sorts matches by quality and test case ID

## Failing Test Cases Analysis

From the integration test run, 6 test cases are failing due to incorrect test case data being returned:

### Data Source Conflicts Identified:

1. **TC-018**: Get_Device_Status 
   - **Expected**: connection_status='online' (from TC-018 data)
   - **Actually Getting**: connection_status='disconnected' (from **TC-040** data)
   - **Root Cause**: Both use same IMEI "352099001234567" but with different device_ids

2. **TC-025**: Get_Billing_CurrentInvoice
   - **Expected**: invoice_id='INV-ACME-202404' (from TC-025 data)
   - **Actually Getting**: invoice_id='INV-ACME-20240601' (from **TC-073** data) 
   - **Root Cause**: Both use same account_id "ACME-2024-001"

3. **TC-043**: Get_Billing_CurrentInvoice
   - **Expected**: invoice_id='INV-20240601-ACME001' (from TC-043 data)
   - **Actually Getting**: invoice_id='INV-2024-0301-ACME001' (from **TC-001** data)
   - **Root Cause**: Both use same account_id "ACME001"

4. **TC-044**: Query_Store_Locations
   - **Expected**: store_id='ACME-TECH-CENTER-01' (from TC-044 data with services=['technical_assistance'])
   - **Actually Getting**: store_ids='GT245','GT186' (from **TC-032** data with services=['support'])
   - **Root Cause**: Both query Springfield with general service filtering, but TC-044 needs specific 'technical_assistance'

5. **TC-053**: Get_Catalog_AddOns
   - **Expected**: 2 specific data services (DAT-BASE-001, DAT-PLUS-002) (from TC-053 data)
   - **Actually Getting**: All catalog services from multiple test cases mixed together
   - **Root Cause**: service_type='data' with null name/category matches too broadly

6. **TC-091**: Query_Store_Locations
   - **Expected**: 3 stores in Ikeja, Lagos (from TC-091 data with services=[], radius_miles=2)
   - **Actually Getting**: 1 store GT-IKJ-MALL-001 (from **TC-075** data with services=['Reuse & Recycle'])
   - **Root Cause**: Both query Ikeja, Lagos but different service filtering - radius_miles and services parameters not being used for matching

### Primary Issue: Query_Store_Locations Parameter Matching
The root cause affects TC-044 and TC-091 where the commented-out services parameter matching (lines 249-258 in app.py) prevents proper differentiation between test cases with the same area/city but different service requirements.

## Solution Strategy: Modify Test Case Parameters (Not Tools)

**Approach**: Instead of modifying the tools themselves, we will modify the original TC- files to use unique parameter combinations that don't conflict with each other. This maintains tool integrity while ensuring test case isolation.

### Specific Parameter Changes Required:

1. **TC-018**: Change IMEI from "352099001234567" to unique value (e.g., "352099001234568")
2. **TC-025**: Change account_id from "ACME-2024-001" to unique value (e.g., "ACME-2024-002") 
3. **TC-043**: Change account_id from "ACME001" to unique value (e.g., "ACME002")
4. **TC-044**: Change area from "Springfield" to unique value (e.g., "Springfield Tech District")
5. **TC-053**: Add more specific service_type/category parameters (e.g., category="manufacturing_data")
6. **TC-091**: Change area from "Ikeja" to unique value (e.g., "Ikeja North") OR change services to unique value

## Implementation Tasks

### Phase 1: Test Case Parameter Isolation
- [ ] **TC-018 Fix**: Update IMEI parameter to avoid conflict with TC-040
- [ ] **TC-025 Fix**: Update account_id parameter to avoid conflict with TC-073
- [ ] **TC-043 Fix**: Update account_id parameter to avoid conflict with TC-001
- [ ] **TC-044 Fix**: Update area parameter to differentiate from TC-032
- [ ] **TC-053 Fix**: Add specific category parameter for unique matching
- [ ] **TC-091 Fix**: Update area or services parameter to differentiate from TC-075

### Phase 2: Tool Enhancement (Optional)
- [ ] **Query_Store_Locations services parameter matching** - Uncomment and fix lines 249-258 in app.py
- [ ] **Query_Store_Locations radius_miles parameter matching** - Uncomment and fix lines 241-248 in app.py
- [ ] **Enhance debugging output** - Show parameter matching logic for troubleshooting

### Phase 3: Testing & Validation
- [ ] **Test fix against all 6 failing test cases**
- [ ] **Verify no regression in existing passing test cases** (88 currently passing)
- [ ] **Update parameter matching documentation** for future maintenance

### Phase 4: Test Case Data Update
- [ ] **Update corresponding tool data files** - Add new parameter combinations to tools/*.json files to match the updated TC- parameters
- [ ] **Maintain data consistency** - Ensure all references use the new parameter values

## Phase 1 Implementation Complete ✅

Successfully updated all 6 failing test case files with unique parameters:

- **TC-018**: IMEI changed from "352099001234567" → "352099001234568"
- **TC-025**: account_id changed from "ACME-2024-001" → "ACME-2024-002"  
- **TC-043**: account_id changed from "ACME001" → "ACME003"
- **TC-044**: area changed from "Springfield" → "Shelbyville"
- **TC-053**: Added name="Basic Data Plan", category="downgrade" parameters
- **TC-091**: Added services=["Customer Support"] parameter

**Current Status**: Test cases still failing as expected (tool files need regeneration to include new parameter data)
**Next Step**: Regenerate tool files to include data entries for the new parameters 