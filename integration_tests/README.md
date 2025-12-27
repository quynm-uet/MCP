# Integration Tests for MCP Servers

Integration tests that start actual MCP servers and test their HTTP and MCP endpoints.

## 📊 Test Coverage

**Total: 32 tests** ✅ All passing

### Test Files

- `tests/test_server_endpoints.py` - **19 tests** - HTTP REST API endpoints
- `tests/test_mcp_protocol.py` - **5 tests** - MCP protocol (JSON-RPC + SSE)  
- `tests/test_external_retail_server.py` - **13 tests** - Server-specific tests

### Coverage by Category

| Category | Tests | What's Tested |
|----------|-------|---------------|
| **Health & Status** | 2 | Server health checks |
| **Sandbox Metadata** | 4 | Server metadata retrieval via REST |
| **Data Patch Generation** | 4 | AI-driven data generation (mocked LLM) |
| **Sandbox Initialization** | 10 | Sandbox creation & data patching |
| **Sandbox State Retrieval** | 6 | State retrieval & caching |
| **MCP Tool Management** | 3 | Tool discovery & execution via MCP |
| **MCP Sandbox Tools** | 2 | Sandbox operations via MCP protocol |
| **Database Endpoints** | 1 | Conversation-based state retrieval |
| **Server Configuration** | 2 | Config validation & OpenAPI docs |

## 🚀 Running Tests

### From project root:

```bash
./scripts/run-all-tests.sh integration
```

### From integration_tests directory:

```bash
uv run pytest -v
```

### Run specific test file:

```bash
uv run pytest tests/test_server_endpoints.py -v
```

### Run specific test:

```bash
uv run pytest tests/test_mcp_protocol.py::TestMCPListTools::test_list_tools_returns_tool_definitions -v
```

## ✅ What's Tested

### HTTP REST API
- ✅ Health checks (`/health`)
- ✅ Sandbox metadata (`/_local/sandbox/metadata`)
- ✅ Sandbox initialization (`/_local/sandbox/init`)
- ✅ Sandbox state retrieval (`/_local/sandbox/{id}`)
- ✅ Data patch generation (`/_local/sandbox/generate_data_patch`)
- ✅ **End-to-end workflow**: Generate data_patch → Apply to sandbox
- ✅ Database state by conversation ID
- ✅ Mount path support (`/external-retail-v3/sandbox/*`)

### MCP Protocol
- ✅ Tool listing (`tools/list`)
- ✅ Tool calling (`tools/call`)
- ✅ Sandbox MCP tools (`__init_sandbox`, `__get_sandbox_state`)
- ✅ JSON-RPC 2.0 compliance
- ✅ SSE (Server-Sent Events) response parsing

### Database & Data Management
- ✅ In-memory database initialization
- ✅ Data patch application
- ✅ Pydantic model validation
- ✅ Namespace-prefixed table names
- ✅ Database hash calculation
- ✅ Conversation-based isolation

### Error Handling
- ✅ 404 for missing resources
- ✅ 422 for validation errors
- ✅ Invalid tool names
- ✅ Invalid data patches

## 🏗️ Test Architecture

### Fixtures
- `test_client` - Session-scoped TestClient with proper lifespan handling
- `async_client` - Async wrapper for TestClient
- `sync_client` - Sync client for non-async tests

### Key Features
- Uses `TestClient` with FastAPI lifespan for MCP session manager
- Tests both `/_local/*` and mount path (`/external-retail-v3/*`) endpoints
- Validates JSON-RPC 2.0 protocol compliance
- Parses SSE (Server-Sent Events) responses
- Mocks LLM calls for deterministic results
- Tests real data models (ProductDetails, Orders, etc.)

## 📝 Test Structure

Each test file is organized into test classes by functionality:

### test_server_endpoints.py
```
TestHealthEndpoint
TestSandboxMetadataEndpoint
TestGenerateDataPatchEndpoint
TestSandboxInitEndpoint
TestSandboxGetStateEndpoint
```

### test_mcp_protocol.py
```
TestMCPListTools
TestMCPCallTool
TestMCPSandboxTools
```

### test_external_retail_server.py
```
TestHealthEndpoint
TestSandboxMetadataEndpoint
TestGenerateDataPatchEndpoint
TestSandboxInitEndpoint
TestSandboxGetStateEndpoint
TestDatabaseEndpoints
TestServerConfiguration
```

## 📖 Detailed Coverage

For comprehensive analysis of test coverage including:
- Detailed breakdown of all 30 tests
- Architectural aspects covered
- Recommendations for future improvements
- Gap analysis

See **[COVERAGE_SUMMARY.md](tests/COVERAGE_SUMMARY.md)**

## 🔧 Requirements

- Server must be importable (installed in the same environment)
- Uses `TestClient` from Starlette for proper lifespan handling
- LLM responses are mocked for deterministic test results
- Python 3.10+

## 🧪 Test Data

Tests use real data models:
- **ProductDetails** from `shopify_pim` toolset
- Namespace-prefixed tables: `external_retail_toolset_shopify_pim_models_products`
- Validates all required fields (sku, name, category, brand, base_price, etc.)
- Tests enum validation (ProductCategory)
