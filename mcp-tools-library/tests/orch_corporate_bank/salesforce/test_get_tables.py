"""Tests for get_tables tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.salesforce.tools.get_tables import (
    GetTables,
    GetTablesInput,
)


class TestGetTables:
    """Test suite for get_tables tool."""

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_tables_success(self, db_with_initial_data, anyio_backend):
        """Test successful retrieval of tables."""
        tool = GetTables()
        request = GetTablesInput()

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert hasattr(response, "tables")
        assert isinstance(response.tables, list)
        assert len(response.tables) == 6  # Exactly 6 tables

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_tables_contains_expected_tables(
        self, db_with_initial_data, anyio_backend
    ):
        """Test that tables contain expected names."""
        tool = GetTables()
        request = GetTablesInput()

        response = await tool.run(db_with_initial_data, request)

        expected_tables = [
            "Accounts",
            "ClientContacts",
            "Employees",
            "ClientMeetings",
            "ActionItems",
            "Prospects",
        ]
        
        assert set(response.tables) == set(expected_tables)

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_tables_idempotent(self, db_with_initial_data, anyio_backend):
        """Test that multiple calls return consistent results."""
        tool = GetTables()
        request = GetTablesInput()

        response1 = await tool.run(db_with_initial_data, request)
        response2 = await tool.run(db_with_initial_data, request)

        assert len(response1.tables) == len(response2.tables)
        assert set(response1.tables) == set(response2.tables)
