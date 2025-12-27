# External Retail Server V3

Multi-domain MCP server hosting multiple business domain integrations with their respective toolsets.

## Overview

This is a **multi-domain MCP server** that hosts multiple independent business domains, each with its own set of tools and configurations.

### Available Domains

1. **external_retail_v3** - External retail operations
2. **internal_retail_v1** - Internal retail operations  
3. **consulting_v1** - Consulting operations
4. **external_booking_v1** - External booking operations
5. **sandbox_auto_insurance_v1** - Auto insurance operations
6. **orch_consulting_v1** - Orchestrated consulting
7. **orch_corporate_bank_v1** - Orchestrated corporate banking
8. etc.

Each domain provides its own:
- Tool integrations (from `mcp_tools_library`)
- Policy and instructions
- Knowledge base snippets
- Data generation rules

## Quick Start

### Installation

```bash
cd mcp_servers/external_retail_server_v3
uv sync
```

### Running the Server

```bash
# HTTP server (serves all domains)
uv run python -m src.main

# Or with custom port
uv run python -m src.main 8080

# Stdio mode for a specific domain
uv run main_stdio --domain external_retail_v3

# With environment override (e.g., thinkingbox)
uv run main_stdio --domain external_retail_v3 --mcp-environment thinkingbox
```

### Running Tests

```bash
# Run all tests
uv run pytest -v

# From repository root
./scripts/pytest-wrapper.sh mcp_servers/external_retail_server_v3
```

## Architecture

This server uses a **multi-domain, library-based architecture**:

### Domain-Based Organization
- Each domain is configured via `application.default.yaml` in its domain folder
- Environment-specific overrides via `application.{environment}.yaml` (e.g., `application.thinkingbox.yaml`)
- Domains are auto-discovered from `src/domains/` directory
- Each domain has independent:
  - Tool configurations
  - Policy files (instruction.md, full_instruction.md)
  - Data generation rules
  - Knowledge base snippets (docindex/)

### Library-Based Tools
- Tool implementations come from `mcp_tools_library`
- Data models come from `mcp_tools_library`
- The server acts as an integration and routing layer

This approach ensures:
- Reusability across domains
- Centralized tool maintenance
- Consistent behavior across deployments
- Easy addition of new domains

## Project Structure

```
external_retail_server_v3/
├── src/
│   ├── domains/                    # Domain configurations
│   │   ├── external_retail_v3/     # External retail domain
│   │   │   ├── application.default.yaml
│   │   │   ├── instruction.md
│   │   │   ├── full_instruction.md
│   │   │   ├── data_generation_rules.md
│   │   │   ├── docindex/           # Knowledge base snippets
│   │   │   └── testcases/          # Domain test cases
│   │   ├── internal_retail_v1/     # Internal retail domain
│   │   ├── consulting_v1/          # Consulting domain
│   │   ├── external_booking_v1/    # Booking domain
│   │   ├── sandbox_auto_insurance_v1/
│   │   ├── orch_consulting_v1/
│   │   └── orch_corporate_bank_v1/
│   ├── domains_configurator.py     # Auto-discovers and loads domains
│   ├── app.py                      # MCP server setup
│   └── main.py                     # Entry points (HTTP & stdio)
├── config/
│   └── mlhub_data_generator.yaml   # Data generator config
├── tests/
│   ├── test_tools_list.py          # Tool loading tests
│   └── test_tool_schemas.py        # Schema validation tests
├── README.md
└── pyproject.toml                  # Dependencies
```

## Available Tools

All tools use underscore notation with namespace prefix (e.g., `zendesk_get_items`, `oms_get_order`).
Tools vary by domain. Each domain configures its own toolsets in `application.default.yaml`.

## Testing

The test suite includes:
- Individual tool functionality tests
- Integration tests across toolsets
- Database state validation
- Domain discovery and loading tests
- Tool registration verification for all domains
- Schema validation tests
- Data generator tool name validation

## Dependencies

- `mcp_core` - Shared MCP server infrastructure
- `mcp_tools_library` - Tool and model library
- `fastapi` - Web framework
- `pydantic` - Data validation
- `odata-query` - OData v4 parser
- `typesense` - Search engine client
- `pyyaml` - YAML configuration parsing
- `uvicorn` - ASGI server

## Contributing

### Adding a New Domain
1. Create a folder in `src/domains/` (e.g., `my_domain_v1`)
2. Add `application.default.yaml` with domain configuration
3. Add policy files: `instruction.md`, `full_instruction.md` (optional)
4. Add `data_generation_rules.md` (optional)
5. Create `docindex/` folder with knowledge base snippets (optional)
6. Domain will be auto-discovered on server startup

### Adding Tools to Existing Domain
1. Add tools to `mcp-tools-library` first
2. Add toolset reference to domain's `application.default.yaml`
3. Run tests to verify tool loading

### Environment Overrides
Create `application.{environment}.yaml` in domain folder to override default config for specific environments (e.g., `application.thinkingbox.yaml`).

## License

See repository root for license information.

