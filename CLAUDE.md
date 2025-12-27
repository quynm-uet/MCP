# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains **MCP (Model Context Protocol) mock tool servers** for Copilot Studio Agents. Each server simulates external service APIs (like Salesforce, SharePoint, Microsoft Teams, etc.) using an in-memory database with JSON-seeded data. The servers expose tools via the MCP protocol and FastAPI HTTP endpoints.

## Key Architecture Concepts

### Multi-Server Architecture
- **mcp_core**: Shared library providing the base Tool class, InMemoryDatabase, server factory, middleware, and testing utilities
- **mcp_servers/**: Individual service implementations (external_retail_server, microsoft_teams, salesforce, etc.)
- Each server is independently deployable with its own database, tools, and test cases
- Template-based server creation via `./scripts/init_server.sh`

### Tool Implementation Pattern
All tools inherit from the abstract `Tool` class (in `mcp_core/src/mcp_core/tool.py`) and must implement:
- `name`: Unique tool identifier
- `description`: What the tool does
- `request_model`: Pydantic model for input validation
- `output_model`: Pydantic model for output structure
- `run(db, request)`: Async execution method that returns the output model

Tools use:
- **Input validation**: Automatically validated against request_model
- **Output validation**: Returns Pydantic model instances
- **Error handling**: Raise `Tool.ExecutionError` for expected errors with descriptive messages
- **Auto-discovery**: Tools are automatically discovered from the tools directory

### Database System
- **InMemoryDatabase**: Provided by mcp_core, stores Pydantic models keyed by class
- Initial data loaded from JSON files in each server's `src/db/` directory
- Each Pydantic model must implement `get_id() -> str` for unique identification
- Database operations: `db.get_all(ModelClass)`, `db.get_by_id(ModelClass, id)`, `db.create(instance)`, `db.update(instance)`
- Per-conversation isolation via middleware for Copilot Studio

## Common Commands

### Development Workflow

**Initialize a new MCP server from template:**
```bash
./scripts/init_server.sh server_name "Server Description"
# Creates mcp_servers/server_name/ with working example tool and tests
```

**Run tests:**
```bash
./scripts/run-all-tests.sh
# Runs all tests (mcp_core, mcp-tools-library, server, integration)

# Run specific test groups:
./scripts/run-all-tests.sh core        # Run mcp_core tests only
./scripts/run-all-tests.sh tools       # Run mcp-tools-library tests only
./scripts/run-all-tests.sh server      # Run server tests only
./scripts/run-all-tests.sh integration # Run integration tests only

# Run with verbose output:
./scripts/run-all-tests.sh -v
```

**Run a server locally:**
```bash
./scripts/run-server.sh mcp_servers/external_retail_server
# Starts server on port 8080 (default)

./scripts/run-server.sh mcp_servers/external_retail_server 9090
# Starts server on custom port
```

**Build Docker image:**
```bash
./scripts/build.sh
# Builds and pushes to Azure Container Registry with version tag

./scripts/build.sh --skip-push
# Builds locally with 'latest' tag only (no push)
```

**Deploy to Kubernetes:**
```bash
./scripts/deploy.sh
# Uses default config: ops/prod/production-external-mock-mcp.aspec.groovy

./scripts/deploy.sh ops/prod/custom-config.aspec.groovy
# Uses specific deployment config
```

### Python Environment

- Uses `uv` for all Python dependency management
- Each server has its own `pyproject.toml` and virtual environment
- DON'T manually create `uv.lock` files - they're auto-generated
- Linting/formatting: `ruff check .` and `ruff format .` (or use `./scripts/run_ruff.sh`)

## Critical Implementation Requirements

### Tool Development Rules
1. **No `Any` type**: Use specific types everywhere - improves type safety and IDE support
2. **Enumerations**: All fields with finite value sets MUST use `Enum` types, not `Literal` or custom validators
3. **Repeatability**: Avoid timestamps and random values in ID generation. Use deterministic patterns:
   ```python
   PREFIX_FOR_NEW_IDS = 'ORDER-2'

   def generate_id(existing_items):
       count = 0
       while True:
           new_id = f"{PREFIX_FOR_NEW_IDS}-{count:06d}"
           if new_id not in existing_items:
               return new_id
           count += 1
   ```
4. **Output models**: Must include `model_config = ConfigDict(extra='forbid')`
5. **Error handling**: Return structured error responses, don't raise exceptions in `run()` (except `Tool.ExecutionError`)
6. **Realistic behavior**: Tools should simulate real-world API behavior with proper validation and edge cases

### Testing Requirements
- Test coverage MUST include: success cases, error conditions, edge cases (empty results), and database state verification
- Use `@pytest.mark.anyio` for async tests
- Create temporary databases with test data in fixtures
- Tests use `tool.run_with_validation(mock_db, request_dict)` for execution
- Each tool needs its own test file in `tests/tools/test_<tool_name>.py`

### Data Quality Standards
- IDs should be realistic (e.g., `ORDER-1644764593` not `1`)
- Dates must be logically consistent (issue dates in past, no expired active items)
- Use consistent formatting (ISO dates, currency in dollars)
- Initial data stored in JSON files matching Pydantic model structure

## Server Creation Workflow

When creating a new MCP server:

1. **Run init script**: `./scripts/init_server.sh your_service "Your Service"`
2. **Review template**: Examine generated `src/app.py`, `src/tools/example_tool.py`, and `src/db/models.py`
3. **Define data models**: Create Pydantic models in `src/db/models.py` with `get_id()` method
4. **Add initial data**: Create JSON files in `src/db/` matching your models
5. **Implement tools**: Create tool classes in `src/tools/` inheriting from `Tool`
6. **Write tests**: Add test files in `tests/tools/` covering all scenarios
7. **Update app.py**: Customize `DATA_GENERATION_RULES` and server metadata
8. **Test**: Run `./scripts/run-all-tests.sh`

## Important File Locations

- **Base Tool class**: `mcp_core/src/mcp_core/tool.py`
- **Database implementation**: `mcp_core/src/mcp_core/db/database.py`
- **Server factory**: `mcp_core/src/mcp_core/server_factory.py`
- **Template server**: `mcp_servers/__template/`
- **Scripts directory**: `scripts/` (all helper scripts with common.sh utilities)

## Tool Implementation Pattern Example

```python
from typing import Type
from pydantic import BaseModel, Field, ConfigDict
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

class CreateOrderInput(BaseModel):
    user_id: str = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID")

class CreateOrderOutput(BaseModel):
    model_config = ConfigDict(extra='forbid')

    order_id: str = Field(..., description="Created order ID")
    message: str = Field(..., description="Success message")
    error: str | None = Field(None, description="Error if failed")

class CreateOrderTool(Tool):
    @property
    def name(self) -> str:
        return "create_order"

    @property
    def description(self) -> str:
        return "Creates a new order for a user with specified products"

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateOrderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateOrderOutput

    async def run(self, db: InMemoryDatabase, request: CreateOrderInput) -> CreateOrderOutput:
        # Validate user exists
        user = db.get_by_id(User, request.user_id)
        if not user:
            raise self.ExecutionError(f"User {request.user_id} not found")

        # Generate deterministic ID
        existing_orders = db.get_all(Order)
        order_id = f"ORDER-2-{len(existing_orders):06d}"

        # Create and save order
        new_order = Order(
            id=order_id,
            user_id=request.user_id,
            product_id=request.product_id,
            status="pending"
        )
        db.create(new_order)

        return CreateOrderOutput(
            order_id=order_id,
            message=f"Order {order_id} created successfully"
        )
```

## Notes on MCP Core Dependency

Servers that depend on `mcp_core` (specified in their `pyproject.toml`) require building from the project root with context of the mcp_core directory. The build script automatically detects this and adjusts the build context accordingly.

## Common Pitfalls to Avoid

- Don't use `Any` type anywhere in the codebase
- Don't use `Literal` unions for enumerations - use proper `Enum` types
- Don't use timestamps or random values in ID generation
- Don't raise arbitrary exceptions in `run()` - use `Tool.ExecutionError`
- Don't forget `model_config = ConfigDict(extra='forbid')` in output models
- Don't skip testing error conditions and edge cases
- Don't manually edit `uv.lock` files
