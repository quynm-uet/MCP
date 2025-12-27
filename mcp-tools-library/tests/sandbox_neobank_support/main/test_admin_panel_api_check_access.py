"""Tests for Admin Panel - Check Access Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.admin_panel_api_check_access import (
    AdminPanelCheckAccessTool,
    AdminPanelCheckAccessInput,
)


@pytest.mark.anyio
async def test_check_admin_panel_access_with_access(db: InMemoryDatabase):
    """Test checking admin panel access for employee with access."""
    tool = AdminPanelCheckAccessTool()
    request = AdminPanelCheckAccessInput(
        email="maria.garcia@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.access_level == "read_write"


@pytest.mark.anyio
async def test_check_admin_panel_access_read_only(db: InMemoryDatabase):
    """Test checking admin panel access for employee with read-only access."""
    tool = AdminPanelCheckAccessTool()
    request = AdminPanelCheckAccessInput(
        email="alex.taylor@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.access_level == "read_only"


@pytest.mark.anyio
async def test_check_admin_panel_access_admin(db: InMemoryDatabase):
    """Test checking admin panel access for employee with admin access."""
    tool = AdminPanelCheckAccessTool()
    request = AdminPanelCheckAccessInput(
        email="jennifer.brown@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.access_level == "admin"


@pytest.mark.anyio
async def test_check_admin_panel_access_without_access(db: InMemoryDatabase):
    """Test checking admin panel access for employee without access."""
    tool = AdminPanelCheckAccessTool()
    request = AdminPanelCheckAccessInput(
        email="emma.wilson@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is False
    assert result.access_level is None


@pytest.mark.anyio
async def test_check_admin_panel_access_employee_not_found(db: InMemoryDatabase):
    """Test checking admin panel access for non-existent employee."""
    tool = AdminPanelCheckAccessTool()
    request = AdminPanelCheckAccessInput(
        email="nonexistent@vdb.com"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)
