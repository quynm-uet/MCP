# Query_Network_Coverage Tool Inconsistencies Analysis

## Summary
Analysis of 12 test cases for Query_Network_Coverage tool revealed several inconsistencies between the tool catalog schema and actual test case data.

## Tool Schema (from catalog)
**Input:** `{"lat": "number", "lng": "number", "network_type": "string (4G|5G|5G_UW)", "address": "string (optional)"}`
**Output:** `{"coverage_available": "boolean", "signal_strength": "string", "network_types": "array", "tower_distance": "number"}`

## Inconsistencies Found

### Input Schema Issues
✅ **No Major Issues Found**
- All required fields (`lat`, `lng`, `network_type`) are present in all test cases
- Optional `address` field is used appropriately in 10 out of 12 test cases
- Field types match expected types (lat/lng as numbers, network_type as string)

### Output Schema Issues

#### 1. **Signal Strength Format Inconsistencies**
Multiple formats used for the `signal_strength` field:
- **TC-010**: "Excellent" (simple string)
- **TC-017**: "strong" (simple string, inconsistent capitalization)
- **TC-076**: "Fair (-98 dBm RSSI, fluctuates during congestion)" (detailed with technical metrics)
- **TC-021**: "No signal" (for no coverage)
- **TC-039**: "Good (RSRP: -88 dBm, SINR: 19 dB)" (detailed technical metrics)
- **TC-015**: "Excellent (-65 dBm)" (with dBm value)
- **TC-003**: "excellent" (lowercase, inconsistent capitalization)
- **TC-058**: "-68 dBm" (technical value only)
- **TC-072**: "none" (for no coverage)
- **TC-033**: "N/A" (for no coverage)
- **TC-009**: "none" (for no coverage)

#### 2. **Network Types Array Format Inconsistencies**
Different formats used for network types:
- **TC-017**: `["4G", "LTE"]` (uses both 4G and LTE)
- **TC-058**: `["4G LTE"]` (combined as single string)
- **TC-072**: `[]` (empty array for no coverage)
- **TC-003**: `["4G", "5G", "5G_UW"]` (includes 5G_UW)
- Most others: `["4G", "5G"]` (standard format)

#### 3. **Tower Distance Issues**
- **TC-072**: `null` (should be a number according to schema)
- All other cases properly use number values

### Pattern Analysis

#### Coverage Available vs Signal Strength
When `coverage_available: false`:
- **TC-021**: Uses "No signal"
- **TC-072**: Uses "none" 
- **TC-033**: Uses "N/A"
- **TC-009**: Uses "none"

**Recommendation**: Standardize to one format for no coverage scenarios.

#### Signal Strength Levels
Current values used:
- "Excellent" / "excellent"
- "Good" 
- "Fair"
- "strong"
- Technical measurements (dBm, RSRP, SINR)

**Recommendation**: Define standard signal strength levels and format.

## Recommendations for Fixes

### 1. Standardize Signal Strength Format
Choose one approach:
- **Option A**: Simple levels ("Excellent", "Good", "Fair", "Poor", "No Signal")
- **Option B**: Technical measurements with units ("Excellent (-65 dBm)", "Good (-88 dBm)")
- **Option C**: Both ("Excellent (-65 dBm)")

**Recommended**: Option C for consistency and technical detail

### 2. Fix Network Types Array
- Standardize "4G LTE" vs "4G", "LTE" as separate elements
- Ensure empty array `[]` only for no coverage scenarios
- Clarify when to use "5G_UW" vs "5G"

### 3. Fix Tower Distance
- **TC-072**: Change `null` to a number (suggest distance to nearest tower even if no coverage)
- Consider using `null` only when distance cannot be determined

### 4. Schema Updates Needed
Consider updating the catalog schema to be more specific:
```json
{
  "signal_strength": "string (format: 'Level (technical_details)' or 'No Signal')",
  "network_types": "array (elements: '4G', '5G', '5G_UW', 'LTE' or empty for no coverage)",
  "tower_distance": "number (distance in miles, or null if unknown)"
}
```

## Test Cases Requiring Updates

### High Priority
- **TC-017**: Capitalize "strong" to "Strong"
- **TC-003**: Capitalize "excellent" to "Excellent"  
- **TC-058**: Convert "-68 dBm" to format like "Good (-68 dBm)"
- **TC-072**: Replace `null` tower_distance with actual number
- **TC-058**: Standardize "4G LTE" to separate array elements

### Medium Priority
- **TC-021, TC-072, TC-033, TC-009**: Standardize no-coverage signal_strength values
- All test cases: Consider adding technical details to simple strength levels

## Implementation Notes
- Most test cases follow the basic schema structure correctly
- Main issues are formatting inconsistencies rather than missing fields
- Tool appears to be working as intended, just needs standardization 