"""Tests for Actimize AML Platform - Check Access Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.actimize_api_check_access import (
    ActimizeCheckAccessTool,
    ActimizeCheckAccessInput,
)


@pytest.mark.anyio
async def test_check_actimize_access_with_access(db: InMemoryDatabase):
    """Test checking Actimize access for employee with access."""
    tool = ActimizeCheckAccessTool()
    request = ActimizeCheckAccessInput(
        email="jennifer.brown@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.access_level == "analyst"


@pytest.mark.anyio
async def test_check_actimize_access_without_access(db: InMemoryDatabase):
    """Test checking Actimize access for employee without access."""
    tool = ActimizeCheckAccessTool()
    request = ActimizeCheckAccessInput(
        email="emma.wilson@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is False
    assert result.access_level is None


@pytest.mark.anyio
async def test_check_actimize_access_employee_not_found(db: InMemoryDatabase):
    """Test checking Actimize access for non-existent employee."""
    tool = ActimizeCheckAccessTool()
    request = ActimizeCheckAccessInput(
        email="nonexistent@vdb.com"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)
