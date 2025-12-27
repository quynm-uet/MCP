"""Tests for get_tables tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.awsdatawarehouse.tools.get_tables import GetTables


@pytest.mark.anyio
async def test_get_tables_returns_list(db_with_initial_data):
    """Test that get_tables returns a list of table names."""
    tool = GetTables()

    result = await tool.run_with_validation(db_with_initial_data, {})

    assert "tables" in result
    assert isinstance(result["tables"], list)
    assert len(result["tables"]) > 0


@pytest.mark.anyio
async def test_get_tables_contains_expected_tables(db_with_initial_data):
    """Test that get_tables returns expected table names."""
    tool = GetTables()

    result = await tool.run_with_validation(db_with_initial_data, {})

    assert "ClientPerformance" in result["tables"]
    assert "ClientFinancials" in result["tables"]


@pytest.mark.anyio
async def test_get_tables_returns_exactly_two_tables(db_with_initial_data):
    """Test that get_tables returns exactly two tables."""
    tool = GetTables()

    result = await tool.run_with_validation(db_with_initial_data, {})

    assert len(result["tables"]) == 2
