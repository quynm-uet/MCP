"""Tests for get_tables tool."""

import pytest

from mcp_tools_library.internal_retail.azure.tools.get_tables import (
    GetTablesInput,
    GetTablesTool,
)


class TestGetTablesTool:
    """Test cases for GetTablesTool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of GetTablesTool."""
        return GetTablesTool()

    @pytest.mark.anyio
    async def test_get_tables_success(self, tool, db_fixture):
        """Test successfully retrieving all tables."""
        # Arrange
        request = GetTablesInput()

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "tables" in result
        assert len(result["tables"]) == 6
        assert "Users" in result["tables"]
        assert "MFAStatus" in result["tables"]
        assert "Groups" in result["tables"]
        assert "GroupMemberships" in result["tables"]
        assert "Licenses" in result["tables"]
        assert "Devices" in result["tables"]

    def test_tool_properties(self, tool):
        """Test that the tool has the correct properties."""
        assert tool.name == "get_tables"
        assert "list all logical tables" in tool.description.lower()

        # Test input schema
        assert "type" in tool.input_schema

        # Test output schema
        assert "type" in tool.output_schema
        assert "required" in tool.output_schema
        assert "tables" in tool.output_schema["required"]
