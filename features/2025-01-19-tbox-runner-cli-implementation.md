# Feature: TBox Runner CLI Implementation

**Status:** Complete

## Requirements
* Create a CLI tool that accepts MCP server name (directory name from external_retail_test/)
* Run MCP stdio server with format: `{server_name}_external_retail_test_stdio`
* Get list of tools from the MCP server
* Spawn background process: `TOLOKA_PROXIED_SERVER={server_name}_stdio thinkingbox-mcp-server`
* Background process should exit when runner tool exits
* Execute thinkingbox-cli command with specific parameters
* Ensure proper cleanup of background processes

## Relevant Source Code

### Core Files
- `tbox_runner/src/main.py` - Current CLI entry point with basic argument parsing
- `tbox_runner/pyproject.toml` - Project configuration with dependencies (fastmcp, thinkingbox, external_retail_test)

### MCP Integration Components
- `tbox_runner/.venv/lib/python3.11/site-packages/mcp/client/stdio/__init__.py` - MCP stdio client implementation with `stdio_client()` function
- `tbox_runner/.venv/lib/python3.11/site-packages/thinkingbox/tools/toolslib/mcp_utils.py` - ThinkingBox MCP utilities with `MCPClient` class and `StdioServerParameters`
- `mcp_servers/external_retail_test/src/main.py` - Example server with `main_stdio()` entry point
- `mcp_servers/external_retail_test/pyproject.toml` - Server configuration showing `external_retail_test_stdio` script

### Related Components/Modules
- `cli/src/mcp_client.py` - Existing MCP client for HTTP connections (for reference)
- `mcp_servers/external_retail_test/src/app.py` - Server app with `run_stdio_server()` function

### Key Functions/Classes
- `stdio_client()` in `mcp/client/stdio/__init__.py:105` - Creates stdio client connection to MCP server subprocess
- `StdioServerParameters` in `mcp/client/stdio/__init__.py:71` - Configuration for stdio server process
- `MCPClient` in `thinkingbox/tools/toolslib/mcp_utils.py:113` - ThinkingBox's MCP client wrapper
- `main_stdio()` in `external_retail_test/src/main.py:33` - Entry point for stdio servers

## Implementation Tasks
- [ ] Analyze current TBox Runner structure and dependencies
- [ ] Implement MCP server name validation and path resolution
- [ ] Add MCP stdio server execution capability
- [ ] Implement tool listing functionality from MCP server
- [ ] Add background process management for thinkingbox-mcp-server
- [ ] Implement thinkingbox-cli command execution
- [ ] Add proper process cleanup and signal handling
- [ ] Add error handling and logging
- [ ] Update CLI argument parsing
- [ ] Test the complete workflow
