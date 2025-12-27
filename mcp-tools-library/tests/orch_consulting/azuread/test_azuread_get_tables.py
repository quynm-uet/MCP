"""Tests for azuread_get_tables tool."""

import pytest
from mcp_tools_library.orch_consulting.azuread.tools.azuread_get_tables import AzureadGetTables


@pytest.mark.anyio
async def test_azuread_get_tables_success(db_with_initial_data):
    """Test successfully getting list of tables."""
    tool = AzureadGetTables()
    
    result = await tool.run_with_validation(db_with_initial_data, {})
    
    assert "tables" in result
    assert isinstance(result["tables"], list)
    assert len(result["tables"]) > 0


@pytest.mark.anyio
async def test_azuread_get_tables_returns_all_tables(db_with_initial_data):
    """Test that all three Azure AD tables are returned."""
    tool = AzureadGetTables()
    
    result = await tool.run_with_validation(db_with_initial_data, {})
    
    tables = result["tables"]
    assert len(tables) == 3
    assert "Users" in tables
    assert "Devices" in tables
    assert "GroupMemberships" in tables


@pytest.mark.anyio
async def test_azuread_get_tables_format(db_with_initial_data):
    """Test that result format is correct."""
    tool = AzureadGetTables()
    
    result = await tool.run_with_validation(db_with_initial_data, {})
    
    # Should return dict with 'tables' key
    assert isinstance(result, dict)
    assert "tables" in result
    # Tables should be a list of strings
    assert isinstance(result["tables"], list)
    for table in result["tables"]:
        assert isinstance(table, str)


@pytest.mark.anyio
async def test_azuread_get_tables_no_input_required(db_with_initial_data):
    """Test that get_tables works without any input parameters."""
    tool = AzureadGetTables()
    
    # Should work with empty dict
    result = await tool.run_with_validation(db_with_initial_data, {})
    
    assert "tables" in result
    assert len(result["tables"]) == 3
