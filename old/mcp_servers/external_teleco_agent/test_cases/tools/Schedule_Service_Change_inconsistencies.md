# Schedule_Service_Change Tool Inconsistencies Report

## Summary
Analysis of `Schedule_Service_Change` tool test cases against the expected schema from `tool_catalog.tsv`.

**Total Test Cases Analyzed**: 14
**Schema Inconsistencies Found**: 5 major inconsistencies

## Expected Schema (from tool_catalog.tsv)

### Input Schema
```json
{
  "account_id": "string",
  "change_type": "string", 
  "effective_date": "date",
  "services": "array"
}
```

### Output Schema
```json
{
  "schedule_id": "string",
  "confirmation": "string",
  "reminder_set": "boolean",
  "billing_preview": "object"
}
```

## Inconsistencies Found

### 1. Input Schema Inconsistencies

#### Test Case TC-029: Extra Input Fields
- **Issue**: Contains `action` and `service_id` fields not defined in catalog
- **Expected**: `account_id`, `change_type`, `effective_date`, `services`
- **Actual**: `account_id`, `action`, `service_id`, `effective_date` (missing `change_type` and `services`)
- **Impact**: This test case uses a completely different input schema

#### Services Field Type Variations
Multiple test cases show `services` field contains different data types:
- **TC-063**: Contains objects with `month` and `download_link` properties
- **TC-055, TC-060, TC-096**: Contains strings (correct as per array type)
- **TC-070**: Contains service identifiers as strings
- **TC-057**: Empty array (valid)

### 2. Output Schema Inconsistencies

#### Missing Output Fields
Several test cases have incomplete output schemas missing required fields from catalog:

**TC-029**: 
- **Missing**: `confirmation`, `reminder_set`, `billing_preview`
- **Extra**: `confirmation_id`, `status`, `billing_impact`
- **Impact**: Uses completely different output structure

#### Billing Preview Field Variations
The `billing_preview` field shows significant structural inconsistencies:

**TC-031**: Contains `current_month` and `next_month` objects with billing details
**TC-060**: Contains `suspension_period`, `charge`, `note` fields  
**TC-063**: Contains `documents` array
**TC-055**: Contains `billing_period`, `charges_suspended`, `estimated_savings`, `service_list`
**TC-096**: Contains `next_invoice_adjustment`, `service_fee_changes` array
**TC-090**: Contains `final_bill_date`, `final_amount_due`, `final_statement_url`
**TC-049**: Contains `period_start`, `period_end`, `total_bills`, `total_amount`
**TC-070, TC-057, TC-014, TC-039, TC-064**: Empty object `{}`
**TC-033**: `null` value instead of object

#### Schedule ID Field Issues
**TC-064**: Contains `null` value instead of required string
**TC-033**: Contains `null` value instead of required string

## Pattern Analysis

### Input Patterns
1. **Account ID variations**: Different formats used across test cases (ACME-MFG-ACC-1297, samuel.green@acme-mfg.com, ACME-001, etc.)
2. **Change Type consistency**: Various change types used (remove_insurance, crash_report_submission, terminate_all, suspend, etc.) - this appears intentional for testing different scenarios
3. **Services array**: Sometimes contains strings, sometimes objects, sometimes empty

### Output Patterns
1. **Schedule ID formats**: Various formats used when not null (svcchg-30942a9b, SCH-987654, etc.)
2. **Billing Preview structure**: Highly inconsistent structure based on change type
3. **Confirmation messages**: All present but vary in content (expected)

## Recommendations

### High Priority Fixes

1. **TC-029 Complete Restructure**: This test case needs to be completely rewritten to match the expected schema or the catalog needs to be updated to reflect an alternative input/output format.

2. **Standardize billing_preview structure**: Either:
   - Update catalog to specify that `billing_preview` can have different structures based on `change_type`, or
   - Standardize all billing previews to a consistent structure

3. **Fix null schedule_id values**: TC-064 and TC-033 should have valid schedule_id strings or the catalog should specify when null is acceptable.

### Medium Priority Fixes

1. **Services field consistency**: Clarify whether services should only contain strings or if objects are acceptable for certain change types.

2. **Account ID format validation**: Consider standardizing account ID formats or documenting acceptable formats.

### Low Priority

1. **Confirmation message standardization**: While content varies appropriately, consider standardizing the structure/format.

## Catalog Update Recommendations

If the current test case usage is intentional, the catalog should be updated to reflect:

1. **Input schema flexibility**: 
```json
{
  "account_id": "string",
  "change_type": "string",
  "effective_date": "date", 
  "services": "array", // Can contain strings or objects depending on change_type
  // Optional alternative fields for special cases:
  "action": "string (optional)",
  "service_id": "string (optional)"
}
```

2. **Output schema flexibility**:
```json
{
  "schedule_id": "string|null", // null when no scheduling occurs
  "confirmation": "string",
  "reminder_set": "boolean", 
  "billing_preview": "object|null", // Structure varies by change_type
  // Alternative output fields for special cases:
  "confirmation_id": "string (optional)",
  "status": "string (optional)",
  "billing_impact": "number (optional)"
}
```

## Action Items

1. **Immediate**: Fix TC-029 to match expected schema or update catalog
2. **Short-term**: Standardize billing_preview structure across all test cases
3. **Medium-term**: Update catalog documentation to reflect actual usage patterns
4. **Long-term**: Consider creating sub-tools for significantly different change types 