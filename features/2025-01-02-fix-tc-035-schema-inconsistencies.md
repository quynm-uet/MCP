# Feature: Fix TC-035 Schema Inconsistencies

**Status:** Complete

## Requirements
* Fix schema inconsistencies in TC-035.json where tool calls are using wrong parameters and responses
* Ensure `Get_Catalog_AddOns` tool call uses correct input schema: `{service_type, name?, category?}`
* Ensure `Get_Billing_CurrentInvoice` tool call uses correct input schema: `{account_id, billing_cycle}`  
* Swap the tool calls so they use their intended parameters and return appropriate responses
* Maintain the logical flow of the test case scenario (checking billing, then finding loyalty offers)
* Preserve the user prompt and expected outcome while fixing the technical implementation

## Relevant Source Code

### Schema Definitions (from tool_catalog.tsv)
- **Get_Billing_CurrentInvoice**: Input `{"account_id": "string", "billing_cycle": "string (current|previous|date)"}`, Output `{"invoice_id": "string", "amount_due": "number", "due_date": "date", "balance": "number", "charges": "array"}`
- **Get_Catalog_AddOns**: Input `{"service_type": "string (streaming|international|data)", "name": "string (optional)", "category": "string (optional)"}`, Output `{"services": "array", "service_id": "string", "price": "number", "description": "string", "eligibility": "boolean"}`

### Test Case Files
- `external_teleco_agent/test_cases/TC-035.json` - Main test case file with incorrect tool interactions
- `external_teleco_agent/test_cases/tools/Get_Catalog_AddOns.json` - Contains TC-035 entry with wrong input/output (lines 171-194)
- `external_teleco_agent/test_cases/tools/Get_Billing_CurrentInvoice.json` - Contains correct billing examples

### Current Issues in TC-035.json
1. **First tool interaction**: Uses `Get_Catalog_AddOns` with billing parameters `{"account_id": "ACME-USER-4832", "billing_cycle": "current"}` and returns billing response
2. **Second tool interaction**: Uses `Get_Billing_CurrentInvoice` with catalog parameters `{"service_type": "data", "category": "retention"}` and returns catalog response
3. **Execution flow steps**: References wrong tool calls in step descriptions (step 2 says "Get_Billing_CurrentInvoice" but calls "Get_Catalog_AddOns")

### Correct Examples
- **Get_Catalog_AddOns**: TC-041 uses `{"service_type": "streaming", "name": "Unlimited Elite retention offer", "category": "retention"}` - similar to what TC-035 needs
- **Get_Billing_CurrentInvoice**: TC-001 uses `{"account_id": "ACME001", "billing_cycle": "current"}` - exactly what TC-035 needs

## Implementation Tasks
- [x] Analyze current TC-035.json structure and identify specific inconsistencies
- [x] Review tool schemas from tool_catalog.tsv to understand correct parameters
- [x] Examine other test cases for proper usage patterns
- [x] Fix the first tool interaction to use correct tool with correct parameters
- [x] Fix the second tool interaction to use correct tool with correct parameters  
- [x] Update execution_flow steps to reflect corrected tool calls
- [x] Validate the fix maintains logical flow and expected outcome
- [x] Test the corrected test case structure 