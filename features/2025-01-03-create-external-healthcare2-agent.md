# Feature: Create External Healthcare2 Agent

**Status:** Complete

## Requirements
* Create a new external healthcare agent based on the mock server guideline template
* Copy and adapt the example-mock-tools-server structure for healthcare domain
* Set up proper project structure with all necessary files
* Configure healthcare-specific tools and endpoints
* Implement test case-driven data management for healthcare scenarios
* Set up integration tests for the new agent
* Ensure authentication middleware is properly configured
* Create proper documentation and configuration files

## Relevant Source Code

### Template Files (example-mock-tools-server/)
- `pyproject.toml` - Project configuration with name="example_mock_tools", script entry points
- `src/app.py` - Main FastAPI app with MCP server setup, tool definitions, and StreamableHTTP handling
- `src/main.py` - Entry point that starts uvicorn server with environment variable loading
- `src/middleware/auth.py` - JWT authentication middleware
- `src/utils.py` - TestCaseLoader and TestCaseResponseProvider for test case-driven data management
- `openapi-mcp.yaml` - OpenAPI 2.0 spec pointing to /mcp/ endpoint for MCP protocol
- `Dockerfile` - Multi-stage Docker build with uv package manager
- `README.md` - Documentation template with ngrok setup instructions
- `tests/test_integration.py` - Integration test template using MCP client
- `test_cases/TC-*.json` - Test case files with tool interactions and responses

### Reference External Agent (external_teleco_agent/)
- `pyproject.toml` - Shows naming pattern: name="teleco_mock_tools"
- `src/app.py` - Complex external agent with custom response providers, input validation
- `openapi-mcp.yaml` - Healthcare-specific API configuration
- Shows patterns for extensive tool definitions and custom parameter handling

### Reference Healthcare Agent (internal_healthcare_agent/)
- `pyproject.toml` - Shows healthcare naming: name="internal_healthcare_agent"
- `src/app.py` - Healthcare-specific tools like Epic EHR, Surescripts, Facets integration
- Healthcare tool examples: Get_Epic_ProviderSchedule, Search_Epic_AppointmentSlots, Get_Epic_LabResults
- Shows healthcare domain vocabulary and parameter patterns

### Key Components to Replicate
- **FastAPI App Setup**: MCP server initialization, StreamableHTTP session manager, CORS middleware
- **Tool Definition Pattern**: `@mcp_server.list_tools()` decorator with types.Tool objects
- **Tool Execution Pattern**: `@mcp_server.call_tool()` decorator with TestCaseResponseProvider
- **Authentication Flow**: AuthMiddleware with JWT validation
- **Test Case Structure**: JSON files with test_case_id, metadata, user_prompt, tool_interactions
- **Docker Configuration**: Multi-stage build with uv, non-root user, proper permissions

## Implementation Tasks
- [x] Copy example-mock-tools-server to external_healthcare2_agent/
- [x] Update pyproject.toml with healthcare2 agent configuration
- [x] Update src/app.py with healthcare-specific MCP server setup
- [x] Update openapi-mcp.yaml with healthcare2 agent details
- [x] Update Dockerfile for healthcare2 agent deployment
- [x] Create healthcare-specific test cases in test_cases/ directory
- [x] Update integration tests for healthcare2 agent
- [x] Create healthcare2-specific tool definitions
- [x] Update README.md with healthcare2 agent documentation
- [x] Set up proper middleware and authentication
- [x] Test the complete agent setup 