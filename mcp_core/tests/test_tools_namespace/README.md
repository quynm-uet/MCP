# Test Tools Namespace

This directory contains a minimal test toolset for testing namespace functionality in `mcp_core`.

See `tests/test_namespace_tools.py::TestNamespaceToolRegistry` for examples of how this toolset is used in tests.

## Structure

```
test_tools_namespace/
├── __init__.py                 # Package marker
├── models.py                   # Pydantic models (TestItem, TestCategory)
├── initial_data/               # Initial test data
│   └── test_items.json         # Sample test items
└── tools/                      # Test tools
    ├── __init__.py             # Package marker
    ├── create_item.py          # Tool for creating test items
    └── list_items.py           # Tool for listing test items
```

## Purpose

This toolset is used to test:
- `register_tool_set()` function in `mcp_core.tool_registry`
- Tool registration with namespace prefixes
- Tool execution with namespace-aware databases
- Integration between tools, models, and databases in a namespace context

## Models

### TestItem
- `id`: Unique identifier
- `name`: Name of the item
- `value`: Numeric value

### TestCategory
- `id`: Unique identifier
- `title`: Title of the category

## Tools

### create_item
Creates a new test item with auto-generated ID.

### list_items
Lists test items with optional filtering by minimum value.

## Usage in Tests

