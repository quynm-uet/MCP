# Feature: Use System Prompt from instruction.txt

**Status:** Planning

## Requirements
* Modify `client.py` to check for an `instruction.txt` file in the current working directory
* Load system prompt content from `instruction.txt` if the file exists
* Fall back to the current hardcoded system prompt if `instruction.txt` doesn't exist
* Ensure the feature works across different agent directories (e.g., `external_teleco_agent/`, `external_manufacturing_agent/`, etc.)
* Handle file reading errors gracefully
* Maintain backward compatibility with existing functionality

## Relevant Source Code

### Core Files
- `cli/src/client.py` - Main test runner containing the hardcoded system prompt
- `cli/src/config.py` - Configuration management class

### Current System Prompt Implementation
- `client.py:58-68` - The `_run_conversation` method contains hardcoded system message:
  ```python
  messages = [
      {
          "role": "system",
          "content": (
              "You are a helpful assistant with access to various tools. "
              "Use the available tools to help answer user questions. "
              "When calling tools, make sure to provide all required parameters."
          )
      }
  ]
  ```

### Existing instruction.txt Files
- `external_teleco_agent/instruction.txt` - Contains custom system prompt with additional context about PORT_REQUEST service ID
- Only one `instruction.txt` file currently exists in the project

### Key Functions/Classes
- `MCPTestRunner._run_conversation()` in `client.py:51` - Where system message is initialized
- `MCPTestRunner.__init__()` in `client.py:23` - Constructor that receives config
- `Config` class in `config.py` - Configuration model using Pydantic

**Status:** Complete

## Implementation Tasks
- [x] Analyze current system prompt implementation in `client.py`
- [x] Create utility function to load system prompt from file
- [x] Modify `_run_conversation` method to use the new system prompt loading logic
- [x] Add error handling for file operations
- [x] Test the implementation with existing `instruction.txt` files
- [x] Ensure backward compatibility when no `instruction.txt` exists 