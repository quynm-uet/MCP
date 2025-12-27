# Create_Prior_Auth Tool Schema Inconsistency Analysis

## Summary

Analysis of Create_Prior_Auth tool comparing expected schema from `tool_catalog.tsv` against actual usage in 4 test cases. Overall schema compliance is **GOOD** with some standardization opportunities identified.

## Expected Schema (from tool_catalog.tsv)

### Input Schema
```json
{
  "member_id": "string", 
  "service_details": "object", 
  "provider_info": "object"
}
```

### Output Schema
```json
{
  "auth_number": "string", 
  "status": "string", 
  "requirements": "array", 
  "timeline": "object", 
  "tracking_url": "string"
}
```

## Test Cases Analyzed
- TC-092: Expedited MRI scan authorization
- TC-031: Knee arthroscopy authorization  
- TC-050: MRI authorization initiation
- TC-003: Enbrel medication authorization

## Input Schema Analysis

### ✅ **COMPLIANT**: All Required Fields Present
All test cases correctly include the three required input parameters:
- `member_id` (string) - ✅ Present in all cases
- `service_details` (object) - ✅ Present in all cases  
- `provider_info` (object) - ✅ Present in all cases

### 🔍 **INCONSISTENCIES IDENTIFIED**: Object Structure Variations

#### 1. service_details Object Field Variations

**Pattern Analysis:**
- **Medical procedures** (TC-092, TC-031, TC-050): Use fields like `service_type`/`procedure`, `diagnosis_code`, `requested_date`/`scheduled_date`, `location`/`facility`
- **Medications** (TC-003): Use fields like `medication`, `dosage`, `diagnosis_code`, `prescription_date`

**Specific Field Inconsistencies:**
| Field Name | TC-092 | TC-031 | TC-050 | TC-003 | Notes |
|------------|--------|--------|--------|--------|-------|
| Service identifier | `service_type` | `procedure` | `procedure` | `medication` | Multiple naming conventions |
| Date field | `requested_date` | `scheduled_date` | `requested_date` | `prescription_date` | Inconsistent date field names |
| Code field | `diagnosis_code` | `CPT_code` | `diagnosis_code` | `diagnosis_code` | TC-031 uses CPT vs diagnosis |
| Location field | `location` | `location` | `facility` | - | TC-050 uses different field name |

#### 2. provider_info Object Field Variations

**Field Structure Inconsistencies:**
| Field | TC-092 | TC-031 | TC-050 | TC-003 | Notes |
|-------|--------|--------|--------|--------|-------|
| Provider ID | `provider_id` | `provider_id` | `provider_id` | `provider_npi` | TC-003 uses different field name |
| Provider name | `name` | `name` | `name` | `provider_name` | TC-003 uses different field name |
| Facility info | `facility` | `facility` | - | `facility_name`, `facility_id` | TC-050 missing, TC-003 splits into two fields |
| Contact info | `contact_phone`, `npi` | `npi` | `contact` (object) | - | Inconsistent contact structure |

## Output Schema Analysis

### ✅ **COMPLIANT**: All Required Fields Present
All test cases include the five required output fields:
- `auth_number` ✅
- `status` ✅  
- `requirements` ✅
- `timeline` ✅
- `tracking_url` ✅

### 🔍 **INCONSISTENCIES IDENTIFIED**: timeline Object Structure

#### Timeline Object Field Variations
| Field Pattern | TC-092 | TC-031 | TC-050 | TC-003 |
|---------------|--------|--------|--------|--------|
| Submission | `submitted` | `submitted_date` | - | `submission_date` |
| Decision/Completion | `estimated_review_completion` | `decision_date` | `decision_expected_within_hours` | `expected_decision_date` |
| Additional fields | `expedited` (boolean) | `valid_until` | `submission_deadline` | - |

**Key Issues:**
1. **Date format inconsistency**: Some use ISO datetime (`2024-06-12T11:23:00Z`), others use date only (`2024-06-03`)
2. **Field naming**: Multiple variations for similar concepts (submitted vs submitted_date vs submission_date)
3. **Decision timeline**: Different approaches (specific datetime vs duration vs date)

### 🔍 **MINOR VARIATIONS**: Field Value Patterns

#### Status Field Variations
- TC-092: `"Pending - Expedited Review"` (descriptive)
- TC-031: `"Approved"` (simple)
- TC-050: `"initiated"` (lowercase)
- TC-003: `"Initiated"` (capitalized)

## Recommendations

### Priority 1: Standardize Object Field Names

#### service_details Standardization:
```json
{
  "service_type": "string",           // Standardize: procedure/medication → service_type
  "service_code": "string",           // Standardize: CPT_code/diagnosis_code → service_code  
  "service_date": "string",           // Standardize: requested_date/scheduled_date → service_date
  "diagnosis_code": "string",         // Keep as standard medical field
  "location": "string",               // Standardize: facility → location
  "additional_details": "object"      // For service-specific fields
}
```

#### provider_info Standardization:
```json
{
  "provider_id": "string",            // Primary identifier
  "provider_name": "string",          // Standardize field name
  "facility_name": "string",          // Standardize facility field
  "npi": "string",                    // Standard healthcare identifier
  "contact": "object"                 // Standardize contact structure
}
```

### Priority 2: Standardize timeline Object Structure
```json
{
  "submitted_date": "datetime",       // ISO format: YYYY-MM-DDTHH:mm:ssZ
  "expected_decision_date": "datetime", // Consistent decision timeline field
  "valid_until": "date",              // Optional: approval expiration
  "expedited": "boolean"              // Optional: priority flag
}
```

### Priority 3: Standardize Status Values
Create enumerated status values:
- `"Initiated"` (standardize capitalization)
- `"Pending"`
- `"Approved"` 
- `"Denied"`
- `"Expired"`

## Pattern Analysis

### Positive Patterns
1. **Core schema compliance**: All test cases follow the basic input/output structure
2. **Consistent data types**: Strings, objects, and arrays used appropriately
3. **Required field coverage**: No missing required fields across any test case

### Areas for Improvement
1. **Object field standardization**: Nested object structures need consistent field naming
2. **Date format consistency**: Mix of date and datetime formats in timeline objects
3. **Enumerated value standards**: Status field values should follow consistent casing/format

## Conclusion

The Create_Prior_Auth tool demonstrates **good overall schema compliance** with the catalog definition. The main inconsistencies are in the internal structure of object parameters (`service_details`, `provider_info`, `timeline`), which suggests the need for more detailed schema specifications for nested objects rather than just specifying them as generic "object" types.

**Recommended Actions:**
1. Update catalog to include detailed nested object schemas
2. Standardize field naming conventions across test cases
3. Implement consistent date/datetime formatting
4. Define enumerated values for status fields 