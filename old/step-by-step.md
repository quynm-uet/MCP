# Goal

Create an agent for gathering valid transcripts and their evaluation.

## What makes a transcript valid?
- **Valid transcripts**: Cases where the agent had a fair chance and tools behaved as expected, regardless of whether the agent behaved correctly or incorrectly
- **Invalid transcripts**: Cases where the agent didn't have a fair chance to behave correctly or there was unexpected tool behavior (both described in detail below)

## What is agent correctness?
Agent correctness means the agent behaves as expected according to the test case design (see Happy/Neg column in Test Cases structure below).

## What is a fair chance to succeed?
- Agent instruction clearly explains the agent's purpose and capabilities
- Tool descriptions accurately describe what each tool does and how to use it
- Together, the agent and tool descriptions provide sufficient guidance for approaching the task correctly

## What is expected tool behavior?
- When a tool is called with arguments from the golden path, it should return the result specified in the golden path
- When not specified in the golden path, but reasonable arguments are provided, the expected answer is returned from the tool

---

# Specification Spreadsheet Structure

## Test Cases
Describes user requests and examples of correct agent behavior for both happy and negative paths

- **TC_ID** - ID of test case
- **User Prompt**
- **Happy/Neg** - indicates if this is a happy path (agent should meet intent) or negative path (agent should appropriately fail)
- **Expected High-Level Answer** - example of correct agent response for the designated path

## Golden Path
Describes what we expect the agent will do

- **TC_ID** - ID of test case
- **intent** - the user's intent that should be satisfied
- **step_by_step** - what steps we are expecting, including tool calls in format "Invoke {tool_id}"
- **input** - expected input for each tool call
- **output** - expected output for each tool call

## Tool Catalog
Describes available tools

- **tool_id**
- **purpose** - description of tool idea
- **input output schema**

## Cross Reference
Maps which test cases use which tools

---

# Step by Step

> **Note on N selection**: N should be adjusted based on the project work. Start with N=1 for the first iteration. For subsequent iterations, select test cases based on Cross Reference to cover tools one by one systematically.

1. **Read the first N test cases from the specification spreadsheet in Google Sheets**

2. **Implement MCPs for all tools from N test cases**
   - When you find something unclear specific to the agent domain:
     - Use Google and ChatGPT to create reasonable assumptions about that
     - Write this assumption as a comment to the specification spreadsheet in Google Sheets
   - When you find inconsistency in data:
     - Behave like with unclear items

3. **Set up agent in Copilot Studio**
   - Provide instructions on what the agent should do
   - Add tools to agent
   - Use ngrok for connection to local machine

4. **For each of N test cases:**
   - Ask User Prompt
   - Evaluate transcript yourself. If it's not valid, change if needed:
     - MCP behavior
     - Agent instruction
     - Tool data (add changed data as comment to input or output column)
     - Tool schema (add fixed tool schema as comment to input or output)

5. **Share agent and create PR**
