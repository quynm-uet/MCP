# Enhanced Tool Test Case Audit Framework

## Core Audit Requirements

For tool **[TOOL_NAME]**:

1. **Audit all parameters for derivability from user input**. If parameter is not derivable - you are allowed to change user_prompt.
2. **Standardize parameter value formats**
3. **Align input/execution_flow/tool_interactions parameters**
4. **Enhance tool responses to support expected_high_level_answer**
5. **Remove any non-derivable context dependencies**
6. **Validate end-to-end workflow feasibility**
8. **Focus on the tool [TOOL_NAME]**
9. **Fix problems one by one, track your progress in separate file** IMPORTAN, do not skip.
10. **Consult @tool_catalog.tsv for reference on how to fix the tool** (but do not be very strict about it)

## Parameter Derivability Validation

For each tool call in the execution flow, perform a **Parameter Traceability Audit**:

### 1. Trace Every Parameter
For each parameter in tool calls, explicitly identify its source:
- ✅ **Directly from user prompt** (quote the exact text)
- ✅ **From previous tool response** (specify which tool and field)
- ✅ **Standard/default value** (explain the logic)
- ✅ **Derived through documented logic** (explain the derivation)
- 
- ❌ **Cannot be traced** = FLAG AS ISSUE

### 2. Flag "Magic Values"
Identify parameters that appear without clear derivation:
- Parameters not mentioned in user prompt
- IDs that seem to be "known" without explanation
- Values that require external context not provided
- Assumed relationships between entities
- Contextual leaps that skip logical steps

### 3. Document Derivation Logic
For each parameter, write the source:
```
✅ claim_id: 'CLM-2024-999888' → SOURCE: [user prompt: "claim #CLM-2024-999888"]
❌ claim_id: 'CLM-2024-999888' → SOURCE: [MISSING - not in user prompt, flag for revision]
✅ include_history: true → SOURCE: [default value for comprehensive lookup]
✅ auth_id: 'PA-2024-DENY' → SOURCE: [user prompt: "auth PA-2024-DENY"]
```

### 4. Required Fixes for Non-Derivable Parameters
- **If parameter cannot be traced** → modify user_prompt to include it
- **If parameter requires lookup** → add intermediate tool call to obtain it
- **If parameter is assumption** → document the assumption clearly
- **If parameter is contextual** → make the context explicit in the user prompt

### 5. Validation Questions to Ask
- "Where did this parameter value come from?"
- "Could a real user provide this information?"
- "What would the system need to know to derive this value?"
- "Are we making unrealistic assumptions about available data?"
- "Does this workflow make sense in a real-world scenario?"

## Red Flags to Watch For

Immediately flag these patterns as derivability issues:

### 🚨 Orphaned IDs
- `claim_id: 'CLM-XYZ'` when user prompt doesn't mention any claim ID
- `auth_id: 'PA-123'` when only service type is mentioned
- `member_id: 'MEM-456'` when no member identifier provided

### 🚨 Assumed Relationships  
- "Parse claim ID associated with..." when no claim ID provided
- "Retrieve related authorization..." without explicit link
- "Check corresponding member..." without member identification

### 🚨 Magic Knowledge
- Steps that assume system knows information not provided
- Parameters that require knowledge beyond the user prompt
- Contextual information that appears without source

### 🚨 Circular References
- Parameters that reference non-existent previous responses
- Dependencies on tools that weren't called
- Forward references to information not yet obtained

### 🚨 Contextual Leaps
- Jumping from general request to specific IDs
- Assuming relationships between different entities
- Inferring specific values from general descriptions

### 🚨 Non-Deterministic Temporal References
- "recent", "last week", "past month", "last 3 months" without specific dates
- Relative temporal terms that change meaning based on execution time
- Time periods that cannot be converted to specific date ranges
- Parameters using relative time that would yield different results when executed at different times

## Action Required for Issues

When you spot these patterns, immediately note:
```
🚨 DERIVABILITY ISSUE: Parameter 'X' appears without clear source in user prompt or previous tool responses
RECOMMENDATION: [Modify user prompt / Add lookup tool / Document assumption / etc.]
```

```
🚨 TEMPORAL DERIVABILITY ISSUE: Non-deterministic temporal reference 'Y' cannot be converted to specific tool parameters
RECOMMENDATION: Replace with specific date ranges (e.g., "from January 1-31, 2025" instead of "last month")
```

## Workflow Validation Checklist

- [ ] **All parameters traceable** to user input or previous tool responses
- [ ] **User prompt realistic** - could a real user provide this information?
- [ ] **Tool sequence logical** - each step builds on previous information
- [ ] **No magic values** - all IDs and specific values have clear sources
- [ ] **Execution flow feasible** - workflow could actually be executed
- [ ] **Response alignment** - tool responses support the expected answer
- [ ] **Context dependencies clear** - any assumptions are documented
- [ ] **Temporal references deterministic** - all time periods use specific dates, not relative terms

## Output Requirements

1. **List all derivability issues found**
2. **Provide specific fixes for each issue**
3. **Update user_prompt if needed** to include missing information
4. **Ensure parameter consistency** across input/execution_flow/tool_interactions
5. **Validate the complete workflow** from user request to final answer

## Success Criteria

A test case passes audit when:
- Every parameter can be traced to a clear source
- The user prompt contains all necessary information
- The workflow is executable in a real system
- No assumptions are made about unavailable data
- The tool responses support the expected high-level answer
- All temporal references are deterministic and use specific absolute dates 