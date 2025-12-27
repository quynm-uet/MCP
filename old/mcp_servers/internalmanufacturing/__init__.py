"""Internal Manufacturing MCP Integration Package.

This package contains the Manufacturing Intelligence MCP integration
that works alongside the retail external mock MCP implementation.
"""

from .manufacturing_mcp.server import app as manufacturing_mcp_app
from .manufacturing_api.server import app as manufacturing_api_app

__all__ = ["manufacturing_mcp_app", "manufacturing_api_app"]