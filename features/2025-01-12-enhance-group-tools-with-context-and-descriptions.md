# Feature: Enhance Group Tools Script with Test Case Context and Tool Descriptions

**Status:** Complete

## Requirements
* Enhance `group_tools.py` to include whole test cases where each tool was used for better context
* Add tool descriptions from `tool_catalog.tsv` file to provide more meaningful information about each tool
* **Include complete test case data as-is for full restoration capability** - Users should be able to restore the original test case from the tool JSON file
* Maintain backward compatibility with existing functionality
* Support processing tool catalogs from different agent directories
* Improve output format to include both original tool interactions and full test case context
* Add tool metadata (purpose, connector type, etc.) from the catalog

## Relevant Source Code

### Core Files
- `common/group_tools.py` - Main script that processes test cases and groups by tool name
- `external_healthcare2_agent/test_cases/tool_catalog.tsv` - Sample tool catalog with descriptions and metadata

### Test Case Structure Analysis
- Test cases have complete structure with:
  - `test_case_id`, `metadata` (audience, category), `user_prompt`, `expected_high_level_answer`
  - `intent`, `execution_flow` (detailed steps), `tool_interactions` (tool, parameters, response)
- Current script only processes `tool_interactions` array

### Key Functions in group_tools.py
- `load_test_case()` in `common/group_tools.py:18` - Loads test case JSON files
- `process_test_case()` in `common/group_tools.py:27` - Extracts tool interactions from test case
- `group_by_tool()` in `common/group_tools.py:46` - Groups interactions by tool name
- `save_tool_files()` in `common/group_tools.py:57` - Saves grouped data to JSON files

### Tool Catalog Structure
- TSV format with columns: Tool_ID, Connector Type, Purpose, Input JSON Schema, Output JSON Schema, etc.
- Multiple catalog files exist in different agent directories
- Catalog files located in `{agent}/test_cases/tool_catalog.tsv` or `{agent}/test_cases/tools/tool_catalog.tsv`

### Current Output Format
- Each tool file contains array of: `{"tool_name", "test_case_id", "input", "output"}`
- Missing: complete test case context, tool descriptions, and metadata

### Enhanced Output Format (Planned)
- Each tool file will contain tool metadata at top level plus array of usage records:
  ```json
  {
    "tool_name": "Get_Claims_Status",
    "tool_metadata": {
      "purpose": "Retrieve claim status and processing details",
      "connector_type": "Native MS/Dynamics 365",
      "input_schema": {...},
      "output_schema": {...}
    },
    "usages": [
      {
        "test_case_id": "TC-001",
        "input": {...},
        "output": {...},
        "complete_test_case": {
          // Full original test case JSON for restoration capability
          "test_case_id": "TC-001",
          "metadata": {...},
          "user_prompt": "...",
          "expected_high_level_answer": "...",
          "tool_interactions": [...],
          // ... all other test case fields
        }
      },
      {
        "test_case_id": "TC-002",
        "input": {...},
        "output": {...},
        "complete_test_case": {
          // Another complete test case
        }
      }
      // ... more usage records
    ]
  }
  ```

## Implementation Tasks
- [x] Analyze current `group_tools.py` structure and functionality
- [x] Analyze `tool_catalog.tsv` format and available fields
- [x] Design enhanced data structure to include complete test case for restoration capability
- [x] Implement tool catalog loading and parsing functionality
- [x] Modify tool grouping logic to include full test case data
- [x] Add tool description enrichment from catalog
- [x] Update command-line interface to support catalog file parameter
- [x] Test enhanced functionality with existing test cases
- [x] Verify test case restoration capability from tool JSON files
- [x] Create restoration script (`restore_testcases.py`) for complete test case recovery
- [x] Update documentation and usage examples

## Implementation Summary

Successfully enhanced the `group_tools.py` script with the following key features:

### Enhanced Features:
1. **Tool Catalog Integration**: Auto-discovers and loads tool catalog files from common locations
2. **Complete Test Case Storage**: Each tool usage record includes the complete original test case
3. **Optimized Output Format**: Tool metadata at top level, usages in array format (no repetition)
4. **Restoration Capability**: Created `restore_testcases.py` script for complete test case recovery

### New Scripts Created:
- **Enhanced `common/group_tools.py`**: 293 lines, includes catalog loading and enhanced data structure
- **New `common/restore_testcases.py`**: 248 lines, provides complete test case restoration

### Key Features Implemented:
- **Tool Metadata Enrichment**: Purpose, connector type, input/output schemas from catalog
- **Complete Test Case Context**: Full test case data for restoration capability
- **Auto-Discovery**: Finds catalog files in multiple common locations
- **Deduplication**: Restoration script handles duplicate test cases across tool files
- **Validation**: Format validation for enhanced tool JSON files
- **Backward Compatibility**: Enhanced script maintains existing functionality

### Test Results:
- ✅ Successfully processed 77 test cases from healthcare agent
- ✅ Generated 26 tool files with enhanced format
- ✅ All 26 tools enriched with catalog metadata
- ✅ Complete restoration verified (restored files identical to originals)
- ✅ Deduplication working (145 extractions → 77 unique test cases) 