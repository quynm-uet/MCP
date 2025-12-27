"""Tests for avature_get_tables tool."""

import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.orch_consulting.avature.tools.avature_get_tables import AvatureGetTables


@pytest.mark.anyio
async def test_avature_get_tables_success():
    """Test successfully getting list of tables."""
    db = InMemoryDatabase(data_dir=None)
    tool = AvatureGetTables()
    
    result = await tool.run_with_validation(db, {})
    
    assert "tables" in result
    assert isinstance(result["tables"], list)
    assert len(result["tables"]) > 0


@pytest.mark.anyio
async def test_avature_get_tables_returns_all_tables():
    """Test that all expected tables are returned."""
    db = InMemoryDatabase(data_dir=None)
    tool = AvatureGetTables()
    
    result = await tool.run_with_validation(db, {})
    
    assert "Candidates" in result["tables"]
    assert "CandidatePersonalInfo" in result["tables"]
    assert "JobRequisitions" in result["tables"]
    assert len(result["tables"]) == 3


@pytest.mark.anyio
async def test_avature_get_tables_format():
    """Test that output format is correct."""
    db = InMemoryDatabase(data_dir=None)
    tool = AvatureGetTables()
    
    result = await tool.run_with_validation(db, {})
    
    # Should have exactly one key: tables
    assert list(result.keys()) == ["tables"]
    
    # All items should be strings
    for table in result["tables"]:
        assert isinstance(table, str)


@pytest.mark.anyio
async def test_avature_get_tables_no_input_required():
    """Test that no input parameters are required."""
    db = InMemoryDatabase(data_dir=None)
    tool = AvatureGetTables()
    
    # Should work with empty input
    result = await tool.run_with_validation(db, {})
    assert "tables" in result
