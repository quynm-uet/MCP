# Check_Port_Eligibility Tool - Schema Inconsistencies

## Overview
Analysis of the Check_Port_Eligibility tool test cases reveals several schema inconsistencies across different test cases (TC-006, TC-083, TC-078).

## Input Schema Inconsistencies

### 1. Phone Number Format
- **TC-006**: `"+15551234567"` (with +1 prefix)
- **TC-083**: `"+15551230099"` (with +1 prefix)  
- **TC-078**: `"5551234567"` (without +1 prefix)

**Issue**: Inconsistent phone number formatting - some include the +1 country code prefix while others don't.

### 2. Current Carrier Format
- **TC-006**: `"VZW"` (abbreviation/code)
- **TC-083**: `"ACME Mobile"` (full company name)
- **TC-078**: `"Verizon Wireless"` (full company name)

**Issue**: Inconsistent carrier identification format - mix of abbreviations and full names.

### 3. Account Number Format
- **TC-006**: `"8429135721"` (numeric string)
- **TC-083**: `"ACME-ACC-785412"` (alphanumeric with prefix)
- **TC-078**: `"8921357246"` (numeric string)

**Issue**: Inconsistent account number formats - some are purely numeric while others include alphanumeric prefixes.

## Output Schema Inconsistencies

### 1. Port Type Values
- **TC-006**: `"mobile"`
- **TC-083**: `"standard"`
- **TC-078**: `"wireless"`

**Issue**: Inconsistent terminology for port types. "mobile" and "wireless" seem to refer to similar concepts but use different terms.

### 2. Estimated Time Format
- **TC-006**: `"4 hours"`
- **TC-083**: `"N/A"`
- **TC-078**: `"2 business days"`

**Issue**: Inconsistent time format representation - mix of hours, business days, and N/A values without standardized units.

### 3. Carrier Code Format
- **TC-006**: `"VZW"` (short abbreviation)
- **TC-083**: `"PREVNET-ACME01"` (prefixed code)
- **TC-078**: `"VERIZON"` (company name in caps)

**Issue**: Inconsistent carrier code formats - no standardized naming convention.

## Recommendations

1. **Standardize phone number format**: Choose either E.164 format (+1XXXXXXXXXX) or national format (XXXXXXXXXX) consistently.

2. **Standardize carrier identification**: Use either carrier codes or full names consistently, not a mix.

3. **Standardize account number format**: Define acceptable formats and validate accordingly.

4. **Standardize port type values**: Create an enumerated list of valid port types (e.g., "wireless", "landline", "voip").

5. **Standardize time estimation format**: Use consistent time units and format (e.g., "4 hours", "2 days", "unavailable").

6. **Standardize carrier codes**: Establish a consistent naming convention for carrier codes. 