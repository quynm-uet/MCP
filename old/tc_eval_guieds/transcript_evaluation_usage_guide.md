# Transcript Evaluation Usage Guide

## Overview
This guide explains how to use the transcript evaluation guidelines to assess agent interactions and produce actionable improvement reports.

## Quick Start

### 1. Gather Required Materials
Before starting evaluation, ensure you have:
- [ ] Interaction transcript to evaluate (e.g., `TC-XXX-transcript.txt`)
- [ ] Test case specification (e.g., `TC-XXX.json`)
- [ ] Golden path definition
- [ ] Tool catalog with descriptions
- [ ] Agent instructions/configuration

### 2. Follow the Evaluation Process
Use the guidelines in this order:
1. **Read `transcript_evaluation_guideline.md`** - Complete evaluation framework
2. **Review `example_transcript_evaluation_report.md`** - See practical application
3. **Use the report template** - Structure your findings consistently

### 3. Create the Evaluation Report
**IMPORTANT**: Create your evaluation report as a markdown file in the same directory as the test case files:
- For test case `TC-XXX.json` with transcript `TC-XXX-transcript.txt`
- Create evaluation report: `TC-XXX-evaluation-report.md`
- Save it in the same directory (e.g., `external_teleco_agent/test_cases/TC-XXX-evaluation-report.md`)

## Key Concepts

### Validity vs Correctness
- **Validity**: Did the agent have a fair chance? Were tools working properly?
- **Correctness**: Did the agent behave as expected for the test case?

These are independent - an agent can be incorrect in a valid transcript (needs improvement) or correct in an invalid transcript (lucky despite issues).

### Fair Chance Criteria
An agent has a fair chance when:
1. Instructions clearly explain its purpose
2. Tool descriptions are accurate and complete
3. Combined guidance enables correct task approach
4. No system failures occur

### Expected Tool Behavior
Tools behave as expected when:
1. Golden path inputs → golden path outputs
2. Reasonable inputs → reasonable outputs
3. Error cases → appropriate error responses

## Evaluation Workflow

### Step 1: Initial Assessment
```
1. Read transcript completely
2. Identify test case and expected path
3. Note user intent from prompt
4. List tools used in interaction
```

### Step 2: Validity Check
```
1. Review agent instructions
   - Are they clear?
   - Do they cover this scenario?
   
2. Check tool descriptions
   - Are they accurate?
   - Do they explain parameters?
   
3. Verify tool behavior
   - Compare with golden path
   - Check for unexpected responses
```

### Step 3: Performance Analysis
```
1. Trace agent reasoning
   - How did it interpret the request?
   - What steps did it take?
   
2. Compare with golden path
   - Expected steps vs actual steps
   - Expected outputs vs actual outputs
   
3. Identify gaps
   - Missing steps
   - Incorrect interpretations
   - Incomplete responses
```

### Step 4: Generate Recommendations
```
1. Categorize issues by priority
   - P1: Prevents task completion
   - P2: Degrades performance
   - P3: Quality improvements
   
2. Write specific fixes
   - Include before/after examples
   - Specify exact locations
   - Provide implementation guidance
```

## Common Patterns to Look For

### 1. Intent Misalignment
**Pattern**: Agent does something different than requested
**Example**: User asks for billing dates, agent provides account summary
**Fix**: Enhance intent recognition in instructions

### 2. Incomplete Data Extraction
**Pattern**: Tool returns data but agent doesn't use all relevant fields
**Example**: Response has dates but agent doesn't mention them
**Fix**: Add field extraction guidance

### 3. Tool Parameter Errors
**Pattern**: Agent calls tool with wrong or missing parameters
**Example**: Missing required account_id parameter
**Fix**: Clarify parameter requirements in tool description

### 4. Response Format Issues
**Pattern**: Agent provides data in unfriendly format
**Example**: Raw JSON instead of natural language
**Fix**: Add response templates

## Writing Effective Recommendations

### DO:
- ✓ Be specific about what to change
- ✓ Include concrete examples
- ✓ Explain why the change helps
- ✓ Consider downstream impacts
- ✓ Prioritize by user impact

### DON'T:
- ✗ Make vague suggestions
- ✗ Assume implementation details
- ✗ Ignore backward compatibility
- ✗ Focus only on symptoms
- ✗ Overcomplicate solutions

## Report Quality Checklist

Before submitting your evaluation report:

### Content Completeness
- [ ] All sections filled out
- [ ] Validity clearly stated with reasoning
- [ ] Performance analysis covers all aspects
- [ ] Recommendations are actionable

### Technical Accuracy
- [ ] Tool calls correctly analyzed
- [ ] Golden path properly referenced
- [ ] Examples are accurate
- [ ] No contradictions

### Clarity and Usefulness
- [ ] Executive summary is concise
- [ ] Findings are well-organized
- [ ] Recommendations are clear
- [ ] Implementation guidance provided

## Tips for Efficient Evaluation

### 1. Use Tools
Create scripts or tools to help with:
- Transcript parsing
- Golden path comparison
- Report generation
- Validation checks

### 2. Build a Library
Maintain collections of:
- Common issues and fixes
- Effective instruction patterns
- Response templates
- Test verification scripts

### 3. Iterate and Improve
- Track which recommendations work
- Update guidelines based on experience
- Share learnings with team
- Refine evaluation process

## Example Evaluation Scenarios

### Scenario 1: Valid but Incorrect
- Agent had all needed information
- Tools worked properly
- Agent misunderstood request
- **Focus**: Improve instructions/training

### Scenario 2: Invalid but Correct
- Tool returned unexpected data
- Agent adapted and succeeded
- **Focus**: Fix tool behavior, document workaround

### Scenario 3: Valid and Correct
- Everything worked as expected
- **Focus**: Document as positive example

### Scenario 4: Invalid and Incorrect
- Multiple issues present
- **Focus**: Fix validity issues first

## Measuring Impact

Track improvement metrics:
1. **Validity Rate**: % of transcripts that are valid
2. **Correctness Rate**: % of valid transcripts with correct behavior
3. **Issue Resolution**: Time to fix identified problems
4. **Regression Rate**: % of fixes that cause new issues

## Next Steps

1. **Practice**: Evaluate a sample transcript using the guidelines
2. **Customize**: Adapt guidelines to your specific domain
3. **Automate**: Build tools to streamline evaluation
4. **Share**: Contribute improvements back to the process

## Resources

- `transcript_evaluation_guideline.md` - Complete framework
- `example_transcript_evaluation_report.md` - Practical example
- `.cursor/rules/inconsistencies_fix.mdc` - Related consistency guidelines
- `step-by-step.md` - Agent development process

Remember: The goal is continuous improvement. Each evaluation should make the system better for users.