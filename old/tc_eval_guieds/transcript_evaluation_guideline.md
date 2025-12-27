# Interaction Transcript Evaluation Guidelines

## Overview
Guidelines for evaluating agent interaction transcripts and producing comprehensive improvement reports. This document provides a systematic approach to assess transcript quality and generate actionable recommendations.

## Evaluation Framework

### Transcript Validity Assessment
A transcript must be evaluated for validity before assessing agent behavior:

#### Valid Transcripts
- Agent had a fair chance to succeed
- Tools behaved as expected per golden path
- Clear agent instructions and tool descriptions provided
- No unexpected system failures

#### Invalid Transcripts  
- Agent lacked sufficient guidance
- Tools returned unexpected results
- System errors prevented normal operation
- Missing or incorrect tool descriptions

### Agent Correctness Criteria
- **Intent Satisfaction**: Agent addresses user's actual intent
- **Path Adherence**: Follows expected happy/negative path appropriately
- **Tool Usage**: Uses tools correctly with proper parameters
- **Response Quality**: Provides accurate, complete responses

## Evaluation Process

### 1. Initial Transcript Analysis
- [ ] Identify test case ID and user prompt
- [ ] Determine expected path (happy/negative)
- [ ] Review golden path expectations
- [ ] Check tool catalog for available tools

### 2. Fair Chance Assessment
Evaluate if the agent had sufficient information:
- [ ] Agent instructions clearly explain purpose and capabilities
- [ ] Tool descriptions accurately describe functionality
- [ ] Combined guidance enables correct task approach
- [ ] No missing critical information

### 3. Tool Behavior Validation
- [ ] Compare actual tool calls with golden path
- [ ] Verify tool responses match expected outputs
- [ ] Check for reasonable handling of edge cases
- [ ] Identify any unexpected tool failures

### 4. Agent Performance Analysis
- [ ] Trace agent's reasoning through transcript
- [ ] Compare actual steps with expected step_by_step
- [ ] Evaluate parameter selection for tool calls
- [ ] Assess response completeness and accuracy

## Report Structure

### Executive Summary
- Transcript ID and test case reference
- Overall validity status (Valid/Invalid)
- Agent performance rating (Correct/Incorrect)
- Key findings summary

### Detailed Findings

#### 1. Validity Analysis
```
Validity Status: [Valid/Invalid]
Reason: [Detailed explanation]

Fair Chance Checklist:
- [ ] Clear agent instructions
- [ ] Accurate tool descriptions  
- [ ] Sufficient task guidance
- [ ] No system failures
```

#### 2. Tool Behavior Analysis
```
Tool Call Analysis:
- Tool: [tool_id]
  - Expected Input: [from golden path]
  - Actual Input: [from transcript]
  - Expected Output: [from golden path]
  - Actual Output: [from transcript]
  - Status: [Matched/Mismatched]
```

#### 3. Agent Behavior Analysis
```
Intent Understanding:
- User Intent: [extracted from prompt]
- Agent Interpretation: [from transcript]
- Alignment: [Correct/Incorrect]

Step Execution:
- Expected Steps: [from golden path]
- Actual Steps: [from transcript]
- Deviations: [list any differences]
```

### Improvement Recommendations

#### Priority 1: Critical Issues
Issues that prevent correct task completion:
- [ ] Missing tool descriptions
- [ ] Incorrect agent instructions
- [ ] Tool implementation errors
- [ ] Schema mismatches

#### Priority 2: Performance Improvements
Enhancements for better agent behavior:
- [ ] Clarify ambiguous instructions
- [ ] Add example usage patterns
- [ ] Improve error handling guidance
- [ ] Enhance tool parameter descriptions

#### Priority 3: Quality Enhancements
Refinements for optimal performance:
- [ ] Standardize response formats
- [ ] Add validation rules
- [ ] Improve naming conventions
- [ ] Enhance documentation

## Specific Improvement Categories

### 1. Agent Instruction Improvements
```
Current Issue: [Description]
Root Cause: [Analysis]
Recommendation: [Specific change]
Example:
  Before: [Current instruction]
  After: [Improved instruction]
```

### 2. Tool Description Enhancements
```
Tool: [tool_id]
Issue: [Description]
Recommendation: [Specific improvement]
Updated Description:
  [Complete enhanced description]
```

### 3. Schema and Data Fixes
```
Location: [File/Tool/Schema]
Issue: [Inconsistency or error]
Fix Required:
  - Update schema definition
  - Standardize data format
  - Add missing fields
  - Correct validation rules
```

### 4. Golden Path Adjustments
```
Test Case: [TC_ID]
Current Golden Path Issue: [Description]
Recommended Changes:
  - Step modifications
  - Input/output corrections
  - Additional validation steps
```

## Validation Checklist

### Pre-Implementation Review
- [ ] All recommendations are specific and actionable
- [ ] Changes maintain backward compatibility
- [ ] No breaking changes to existing functionality
- [ ] Clear implementation priority assigned

### Post-Implementation Validation
- [ ] Re-run transcript with changes
- [ ] Verify issue resolution
- [ ] Check for regression in other areas
- [ ] Document changes made

## Common Issues and Solutions

### Issue: Ambiguous User Intent
**Symptom**: Agent misinterprets user request
**Solution**: 
- Enhance agent instructions with intent clarification examples
- Add disambiguation prompts
- Improve context understanding guidance

### Issue: Tool Parameter Confusion
**Symptom**: Incorrect parameters passed to tools
**Solution**:
- Clarify parameter descriptions
- Add parameter validation rules
- Provide usage examples

### Issue: Incomplete Responses
**Symptom**: Agent provides partial information
**Solution**:
- Define completeness criteria in instructions
- Add response validation checks
- Specify required response elements

### Issue: Error Handling Failures
**Symptom**: Agent doesn't handle tool errors gracefully
**Solution**:
- Add error handling instructions
- Define fallback strategies
- Provide error message templates

## Report Generation Guidelines

### 1. Objective Analysis
- Focus on factual observations
- Avoid subjective judgments
- Use specific examples from transcript

### 2. Actionable Recommendations
- Provide concrete changes
- Include before/after examples
- Specify implementation location

### 3. Priority Assignment
- Consider impact on user experience
- Evaluate implementation complexity
- Balance quick wins with long-term improvements

### 4. Traceability
- Link findings to specific transcript sections
- Reference relevant documentation
- Maintain clear audit trail

## Quality Metrics

### Transcript Quality Score
Calculate based on:
- Validity (Pass/Fail)
- Intent satisfaction (0-100%)
- Tool usage accuracy (0-100%)
- Response completeness (0-100%)

### Improvement Impact Assessment
Evaluate recommendations by:
- User experience improvement
- Error reduction potential
- Implementation effort required
- Risk of regression

## Best Practices

### For Evaluators
1. Review complete transcript before making judgments
2. Consider context and user perspective
3. Validate findings against documentation
4. Prioritize user-impacting issues

### For Report Writers
1. Use clear, technical language
2. Provide specific examples
3. Include implementation guidance
4. Consider downstream impacts

### For Implementers
1. Review all recommendations before starting
2. Test changes incrementally
3. Validate against multiple test cases
4. Document all modifications

## Report Output Guidelines

### File Naming and Location
When creating evaluation reports:
1. **File Name**: Use the pattern `TC-XXX-evaluation-report.md`
2. **Location**: Save in the same directory as the test case files
3. **Example**: For `external_teleco_agent/test_cases/TC-001.json`, create `external_teleco_agent/test_cases/TC-001-evaluation-report.md`

### Report Creation Process
1. Analyze the transcript against the test case
2. Follow the evaluation framework in this guide
3. Use the report template below
4. Save the markdown file alongside the test case

## Appendix: Report Template

```markdown
# Transcript Evaluation Report - [TC-XXX]

## Metadata
- Transcript ID: [TC-XXX-transcript]
- Test Case: [TC-XXX]
- Date: [Evaluation Date]
- Evaluator: [Name/System]

## Executive Summary
[Brief overview of findings]

## Validity Assessment
[Detailed validity analysis]

## Performance Analysis
[Agent behavior evaluation]

## Recommendations
### Priority 1: Critical
[List of critical fixes]

### Priority 2: Important
[List of important improvements]

### Priority 3: Enhancement
[List of quality enhancements]

## Implementation Plan
[Suggested implementation sequence]

## Validation Requirements
[Post-implementation validation steps]