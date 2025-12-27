"""Test tool schemas for external retail server."""

from mcp_core.testing.base_tool_schema_tests import BaseTestToolSchemas
from mcp_core.tool_registry import get_all_tool_maps


class TestToolSchemas(BaseTestToolSchemas):
    """Test tool schemas using common base tests."""

    __test__ = True

    def get_tool_map(self):
        """Return the tool map for all domains in the server."""
        all_maps = get_all_tool_maps()
        # Merge all domain tool maps into one for testing
        merged_tools = {}
        for domain, tools in all_maps.items():
            merged_tools.update(tools)
        return merged_tools

