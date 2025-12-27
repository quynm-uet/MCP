# Fair Chance for Agent Success

## What is a Fair Chance?

A **fair chance** means the agent has been provided with sufficient, accurate, and complete information to successfully complete its assigned task. This is a fundamental principle for evaluating whether a transcript is valid for testing purposes.

## Four Sources of Information for Fair Chance

An agent can draw from four key sources of information to successfully complete a task:

### 1. Prompt
- **User Input**: The specific request or question from the user

### 2. Tool Description
- **Functionality**: What each tool does and how to use it
- **Parameters**: Required vs optional parameters and their expected formats

### 3. Agent Instruction
- **Purpose**: The agent's role and capabilities
- **Guidelines**: How to approach different types of requests

### 4. Reasonable Additional Questions to User
For now, we assume that the agent can ask the user additional questions.
- **Parameter Values**: Requesting specific IDs, dates, or other required data
- **Preferences**: Asking for user preferences when multiple options exist

## Core Components of Fair Chance

### 1. Accurate Tool Descriptions
- **Functionality**: Tool descriptions accurately describe what each tool does and how to use it
- **Parameters**: Clear specification of required vs optional parameters
- **Expected Behavior**: What responses to expect under normal circumstances

### 2. Correct Tool Behavior
- When a tool is called with arguments from the golden path, it should return the result specified in the golden path
- When not specified in the golden path, but reasonable arguments are provided, the expected answer is returned from the tool

### 3. Clear Agent Instructions
- **Purpose**: Agent instructions clearly explain the agent's purpose and capabilities
- **Scope**: Defines what the agent can and cannot do
- **Approach**: Provides guidance on how to approach different types of requests

### 4. Sufficient Guidance
- **Completeness**: Together, the agent and tool descriptions provide sufficient guidance for approaching the task correctly
- **Clarity**: No ambiguity about how to handle common scenarios
- **Coverage**: Instructions cover the expected use cases

## What Constitutes an Unfair Situation?

### System Issues
- Tools that don't exist or are incorrectly named
- Tool schemas that don't match implementation
- Tools do not return expected golden path results when called properly
- Missing or incorrect parameter specifications

### Information Gaps
- Required tool chains are not derivable from the information provided to the agent. For example, we expect that the agent will run an additional tool without explicit instruction.

## Fair Chance Evaluation Principle

**Core Rule**: Only fix what prevents the agent from:
1. Successfully calling the required tools
2. Generating the expected answer from tool responses

**Minimal Intervention**: Don't over-correct by changing entire scenarios when only small parameter fixes are needed. Preserve the original business intent whenever possible.

A fair chance doesn't guarantee success—it ensures that success or failure can be attributed to the agent's performance rather than inadequate setup or impossible requirements.
