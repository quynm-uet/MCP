# Testcase Issues Found During Testing

## TC-002: Inconsistent Timestamp Expectations
- **Issue**: The testcase has inconsistent timestamp expectations between `execution_flow` and `tool_interactions` sections
- **Details**: 
  - In `execution_flow`, the test expects timestamps like `CURRENT_TIMESTAMP_MINUS_2_DAYS`
  - In `tool_interactions`, the same test expects `CURRENT_TIMESTAMP`
- **Impact**: Cannot achieve 100% test success as the tool can only return one format
- **Recommendation**: Update testcase to use consistent timestamp format in both sections

## TC-062 and TC-075: Unicode Character Issues
- **Issue**: Smart quotes (') vs regular quotes (') causing string comparison failures
- **Details**:
  - TC-062: "OSHA's" contains a smart quote character
  - TC-075: "supplier's" contains a smart quote character
- **Impact**: String comparisons fail even though content is semantically identical
- **Recommendation**: Standardize to use regular ASCII quotes in all testcases

## TC-102: URL Format Inconsistency
- **Issue**: The testcase expects different URL formats in different sections
- **Details**: Unclear whether URL should be `https://sahara.com/audit/q2_results` or `https://sahara.com/audit/2147/q2_2024_results`
- **Impact**: Test fails due to mismatched URL format
- **Recommendation**: Clarify and standardize the expected URL format