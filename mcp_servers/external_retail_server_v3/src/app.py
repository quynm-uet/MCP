"""External Retail MCP Server Application."""

import os
from typing import Optional

from mcp_core import create_mcp_app

from .domains_configurator import create_domain_registry

# Path to data generator config (local to this server)
# Works the same in both Docker and local development
BASE_DIR = os.path.dirname(__file__)
DATA_GENERATOR_CONFIG_PATH = os.path.join(
    os.path.dirname(BASE_DIR),  # Go up from /app/src to /app
    "config",
    "mlhub_data_generator.yaml"
)


def create_server(
    enable_sandbox_mcp_tools: bool = False,
    data_generator_config_path: Optional[str] = None,
    environment: Optional[str] = None,
):
    """Create MCP server and FastAPI app with optional sandbox tools.

    Args:
        enable_sandbox_mcp_tools: Enable sandbox MCP tools for testing.
        data_generator_config_path: Path to data generator config file.
        environment: Environment name for config overrides (e.g., 'thinkingbox').
            If not provided, uses MCP_ENVIRONMENT environment variable.

    Returns:
        Tuple of (mcp_server, fastapi_app).
    """
    # Use provided environment or fall back to environment variable
    env = environment or os.environ.get("MCP_ENVIRONMENT")

    domain_registry = create_domain_registry(environment=env)

    return create_mcp_app(
        domain_registry=domain_registry,
        enable_sandbox_mcp_tools=enable_sandbox_mcp_tools,
        data_generator_config_path=data_generator_config_path,
    )
