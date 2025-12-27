"""Tests for get_tables tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.dataverse.tools.get_tables import GetTables


class TestGetTables:
    """Test cases for GetTables tool."""

    @pytest.fixture
    def get_tables_tool(self):
        """Create GetTables instance."""
        return GetTables()

    @pytest.mark.anyio
    async def test_get_tables_success(self, get_tables_tool, db_with_initial_data):
        """Test successful retrieval of tables list."""
        result = await get_tables_tool.run_with_validation(
            db_with_initial_data,
            {}
        )
        
        assert "tables" in result
        assert isinstance(result["tables"], list)
        assert len(result["tables"]) == 1
        assert "ClientPortalAccess" in result["tables"]

    @pytest.mark.anyio
    async def test_get_tables_returns_correct_order(self, get_tables_tool, db_with_initial_data):
        """Test that tables are returned in correct order."""
        result = await get_tables_tool.run_with_validation(
            db_with_initial_data,
            {}
        )
        
        assert result["tables"][0] == "ClientPortalAccess"

    @pytest.mark.anyio
    async def test_get_tables_idempotent(self, get_tables_tool, db_with_initial_data):
        """Test that get_tables is idempotent."""
        result1 = await get_tables_tool.run_with_validation(
            db_with_initial_data,
            {}
        )
        result2 = await get_tables_tool.run_with_validation(
            db_with_initial_data,
            {}
        )
        
        assert result1 == result2
