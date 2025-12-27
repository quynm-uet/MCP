# MCP Tools Library

Reusable library of MCP tool sets that can be used across different domains.

## Structure

```
mcp-tools-library/
├── src/
│   └── mcp_tools_library/
│       ├── excel/              # Excel Online tools
│       │   ├── tools/          # Tool implementations
│       │   ├── models.py       # Pydantic models
│       │   └── initial_data/   # JSON seed data
│       ├── zendesk/            # Zendesk tools
│       │   ├── tools/          # Tool implementations
│       │   ├── models.py       # Pydantic models
│       │   └── initial_data/   # JSON seed data
│       └── ...
└── tests/                      # Tests for each tool set
```

## Usage

### Installation

```bash
cd mcp_servers/your_server
uv pip install -e ../../mcp-tools-library
```

Or add to `pyproject.toml`:
```toml
[tool.uv.sources]
mcp_tools_library = { path = "../../mcp-tools-library", editable = true }
```

### Using in domain configuration

Add toolsets to your domain's YAML configuration file (e.g., `application.default.yaml`):

```yaml
# Single toolset
extra_tools:
  - path: mcp_tools_library.internal_retail.zendesk
    namespace: zendesk
```

### Multiple toolsets

```yaml
extra_tools:
  - path: mcp_tools_library.internal_retail.zendesk
    namespace: zendesk
  
  - path: mcp_tools_library.internal_retail.excel
    namespace: excel
  
  - path: mcp_tools_library.internal_retail.jira
    namespace: jira
```

Tools will be automatically registered with namespace prefix:
- `zendesk_create_item`
- `zendesk_get_items`
- `excel_create_table`
- `jira_create_issue`

## Convention over Configuration

Each tool set must follow this structure:

```
your_toolset/
├── __init__.py
├── tools/              # Tool implementations (required)
│   ├── __init__.py
│   └── *.py
├── models.py           # Pydantic models (required)
└── initial_data/       # JSON seed data (required)
    └── *.json
```

Paths are automatically resolved:
- `tools/` → tool implementations
- `models.py` → data models
- `initial_data/` → seed data

## Testing

### Automatic Schema Validation

The library includes automatic schema validation for all tools via `tests/test_all_tool_schemas.py`. This test:

- **Automatically discovers all toolsets** in the library by scanning for directories with `tools/` subdirectories
- **Validates tool schemas** using `BaseTestToolSchemas` from `mcp_core`
- **Runs independently** of server registration - tools are tested even if not used in any server
- **Ensures quality** by checking:
  - No `$ref` in schemas
  - All parameters have examples
  - Proper schema structure
  - Examples match parameter types
  - All fields have descriptions
  - Schema generation consistency
  - No `error` fields in output models

### Running Tests

```bash
# Run all library tests
cd mcp-tools-library
uv run pytest

# Run only schema validation tests
uv run pytest tests/test_all_tool_schemas.py -v

# Run from project root using script
./scripts/run-all-tests.sh tools
```