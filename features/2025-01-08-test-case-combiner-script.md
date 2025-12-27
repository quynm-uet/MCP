# Feature: Test Case Combiner Script

**Status:** Complete

## Requirements
* Create a command-line script in `/common` directory that combines TC-*.json files from a specified directory
* Accept directory path as command-line argument (e.g., `external_teleco_agent/test_cases/`)
* Support range filtering (e.g., from tc-001 to tc-050) through max text parameter
* Support random sampling with configurable sample size (e.g., 10 random files)
* Output combined data as a single JSON array in a new file
* Sampling should be a separate, optional parameter from range filtering
* Handle file I/O errors gracefully
* Provide clear command-line interface with help documentation

## Relevant Source Code

### Core Files
- `common/group_tools.py` - Reference implementation showing argparse usage, file processing patterns, JSON handling, and directory scanning logic
- `common/generate_test_case_jsons.py` - Reference for JSON processing, file validation, and error handling patterns

### Test Case Structure Analysis  
- `external_teleco_agent/test_cases/TC-*.json` - Target file format with consistent structure:
  - `test_case_id`: String identifier (e.g., "TC-001")
  - `metadata`: Object with audience/category
  - `user_prompt`: String
  - `expected_high_level_answer`: String  
  - `tool_interactions`: Array of tool call objects
  - Additional fields: intent, execution_flow

### Key Functions/Classes
- `argparse.ArgumentParser()` in existing scripts - Command-line argument parsing
- `pathlib.Path.glob()` in `group_tools.py:126` - File pattern matching for JSON files
- `json.load()/json.dump()` in multiple files - JSON file operations
- Error handling patterns throughout existing scripts for file I/O

## Implementation Tasks
- [x] Create `combine_test_cases.py` script in `/common` directory
- [x] Set up argparse with required arguments: directory path, optional max range (e.g., --max-tc 050), optional sample size (e.g., --sample 10)
- [x] Implement TC-*.json file discovery using pathlib.Path.glob("TC-*.json")
- [x] Add range filtering logic to process files from TC-001 to TC-{max} format
- [x] Implement random sampling using Python's random.sample() for specified sample size
- [x] Create JSON combination logic that loads each file and appends to master array
- [x] Add comprehensive error handling for missing files, invalid JSON, permission errors
- [x] Generate output file with descriptive name (e.g., "combined_tc_001-050_sample10.json")
- [x] Add CLI help documentation with usage examples
- [x] Test with external_teleco_agent test cases (94 files available)
- [x] Validate combined JSON structure and file integrity 