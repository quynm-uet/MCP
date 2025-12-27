"""Tests for Quantivate Compliance - Check Access Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.quantivate_api_check_access import (
    QuantivateCheckAccessTool,
    QuantivateCheckAccessInput,
)


@pytest.mark.anyio
async def test_check_quantivate_access_with_access(db: InMemoryDatabase):
    """Test checking Quantivate access for employee with access."""
    tool = QuantivateCheckAccessTool()
    request = QuantivateCheckAccessInput(
        email="jennifer.brown@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.role == "case_manager"


@pytest.mark.anyio
async def test_check_quantivate_access_without_access(db: InMemoryDatabase):
    """Test checking Quantivate access for employee without access."""
    tool = QuantivateCheckAccessTool()
    request = QuantivateCheckAccessInput(
        email="john.smith@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is False
    assert result.role is None


@pytest.mark.anyio
async def test_check_quantivate_access_employee_not_found(db: InMemoryDatabase):
    """Test checking Quantivate access for non-existent employee."""
    tool = QuantivateCheckAccessTool()
    request = QuantivateCheckAccessInput(
        email="nonexistent@vdb.com"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)
