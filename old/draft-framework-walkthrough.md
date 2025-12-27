## Framework Reference
```
1. Convert Excel -> JSON
   Convert the "Golden path" tab from Excel (with test cases, inputs, and expected outputs) into JSON files. As I see it, Renaud's format is a little bit better to be converted back to Excel and for later evaluation as it has grouping by a test-case and not just the tool.
2. For each tool:
   2.1 Align input/output schemas and fix the test case JSONs accordingly.
   2.2 Group inputs/outputs by tool/entity (assuming a 1:1 entity-to-tool relationship) and store the data JSONs in the Tools Server.
   2.3 Create code to load data JSONs and serve them via MCP (preferred) or REST — this will be the tool implementation.
   2.4 Create unit tests to verify that, for each test case, the implemented tool returns the expected output.
   2.5 Repeat steps 2.1–2.4 until all tests pass and schemas are consistent.
3. Connect tools to the agent
   Run several test cases — if needed, go back to step 2.
4. Export results
   Convert the finalized test cases back to Excel (or directly into A9S tasks for annotation).
```
## Implementation

1. Convert Excel -> JSON

Download as tsv tab 3_Golden_Paths of your Excel (example: `internal_healthcare_agent/test_cases/golden_path.tsv)`
Download as tsv tab 2_User_Test_Cases of your Excel (example: `internal_healthcare_agent/test_cases/user_test_cases.tsv)`
Download as tsv tab 4_MCP_Tool_Catalog of your Excel (example: `internal_healthcare_agent/test_cases/tool_catalog.tsv)`

Call script `common/generate_test_case_jsons.py`. 
Example:
```
python common/generate_test_case_jsons.py internal_healthcare_agent/test_cases/golden_path.tsv -u internal_healthcare_agent/test_cases/user_test_cases.tsv -o internal_healthcare_agent/test_cases
```

2.1 Align input/output schemas and fix the test case JSONs accordingly.

Group tools first with script `common/group_tools.py`.
Example:
```
python common/group_tools.py internal_healthcare_agent/test_cases internal_healthcare_agent/test_cases/tools
```

Run following prompt to analyse inconsistencies:
```
For each tool in @/tools  directory validate that input and output schemes for that tool are consistent across calls (array item in the file).
Look for desirable schemas and tools description at @tool_catalog.tsv. If parameter or return value is ommited somewhere - it is either optional (for inputs) or missed and should be filled (for outputs).
If not write about them (inconsistency) in internal_healthcare_agent/test_cases/incosistences.txt.
```

Run following prompt to fix inconsitences:
```
Fix inconsitences described in @inconsistences.txt follow protocol @feature_development_protocol.mdc and rules @fix-inconsistences-guidline.mdc
```

```
Fix inconsitences described @inconsistencies.txt  follow protocol@feature_development_protocol.mdc c and rules @fix-inconsistences-guidline.mdc . grouped tools are located @/tools . start from tools with most calls
```


2.3
plese implement internal_healthcare_agent based on example @/example-mock-tools-server  using @feature_development_protocol.mdc   and @mock-server-guideline.mdc . refrenece testcases are located at @/test_cases 

**TODO Generate tools and tests**

./scripts/cli_wrapper.sh --model openai internal_healthcare_agent/test_cases/TC-029.json