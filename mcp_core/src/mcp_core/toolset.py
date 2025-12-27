"""ToolSet configuration for MCP servers."""

from typing import Optional

from pydantic import BaseModel, Field


class ToolSet(BaseModel):
    """
    Configuration for a tool set that can be mounted in an MCP server.
    
    By default, tools are mounted at the root level without any prefix.
    Optionally, a namespace can be specified to prefix all tool names
    with "{namespace}_" (e.g., "zendesk_get_items").
    
    Example:
        # Mount tools at root (no prefix)
        ToolSet(path="mcp_tools_library.oms")
        
        # Mount tools with namespace prefix
        ToolSet(path="mcp_tools_library.zendesk", namespace="zendesk")
    """
    
    path: str = Field(
        ...,
        description="Python import path to the tool set module (e.g., 'mcp_tools_library.zendesk')"
    )
    
    namespace: Optional[str] = Field(
        default=None,
        description=(
            "Optional namespace prefix for tools. If provided, all tools will be "
            "prefixed with '{namespace}_'. If None, tools are mounted at root without prefix."
        )
    )

    def __repr__(self) -> str:
        if self.namespace:
            return f"ToolSet(path={self.path!r}, namespace={self.namespace!r})"
        return f"ToolSet(path={self.path!r})"

