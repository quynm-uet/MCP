# Feature: Extract shared mcp_core and scaffold microsoft_teams server

Status: Finalized

## Requirements
- Extract shared infrastructure into mcp_core
- Scaffold new server mcp_servers/microsoft_teams using mcp_core
- Keep external_retail_test unchanged (reference only)
- Use relative, editable dependency mapping (no absolute file URLs)

## Relevant Source Code

Core (new library):
- mcp_core/src/mcp_core/db/database.py (InMemoryDatabase)
- mcp_core/src/mcp_core/db/cache.py (DatabaseCache)
- mcp_core/src/mcp_core/middleware/auth.py (AuthMiddleware)
- mcp_core/src/mcp_core/middleware/conversation_db.py (DatabaseLoaderMiddleware)
- mcp_core/src/mcp_core/tool.py (base Tool; run() returns BaseModel)
- mcp_core/src/mcp_core/tool_registry.py (tool discovery + MCP tool definitions)
- mcp_core/src/mcp_core/utils/schema_utils.py (inline $ref)
- mcp_core/src/mcp_core/utils/testcases.py (testcase loader/provider)
- mcp_core/src/mcp_core/utils/validation.py (DB hash/state, golden set)
- mcp_core/src/mcp_core/models/validation_models.py (pydantic models)
- mcp_core/src/mcp_core/server_factory.py (app factory; mounts /mcp; derives sandbox base path)
- mcp_core/src/mcp_core/testing/tool_schema_tests.py (schema validators)
- mcp_core/src/mcp_core/testing/base_tool_schema_tests.py (abstract base test)

Microsoft Teams (new server):
- mcp_servers/microsoft_teams/pyproject.toml (uv sources -> ../../mcp_core)
- mcp_servers/microsoft_teams/src/app.py (create_mcp_app)
- mcp_servers/microsoft_teams/src/tools/get_team_details.py (example tool)
- mcp_servers/microsoft_teams/tests/ (sandbox API tests, tool tests, schema tests via base)

## Implementation Tasks
- [x] Create mcp_core package with shared components
- [x] Implement server factory and endpoints
- [x] Update Tool contract to return BaseModel
- [x] Add reusable schema tests and base class in mcp_core
- [x] Scaffold microsoft_teams server and tests
- [x] Configure relative local dependency via uv sources
- [x] Run and pass tests

## Notes
- Sandbox endpoints mounted under the server base (derived from http_mount_path without /mcp)
- microsoft_teams tests: 7 passed, 1 deselected
