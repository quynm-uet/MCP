"""Tests for BI Platform - Check Access Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.bi_platform_api_check_access import (
    BICheckAccessTool,
    BICheckAccessInput,
)


@pytest.mark.anyio
async def test_check_bi_access_with_dashboards(db: InMemoryDatabase):
    """Test checking BI access for employee with dashboard access."""
    tool = BICheckAccessTool()
    request = BICheckAccessInput(
        email="john.smith@vdb.com",
        platform="tableau"
    )
    
    result = await tool.run(db, request)
    
    assert len(result.accessible_dashboards) == 1
    assert result.accessible_dashboards[0].dashboard_id == "DASH-MARKETING-001"
    assert result.accessible_dashboards[0].dashboard_name == "Marketing Dashboard"
    assert result.accessible_dashboards[0].permission_level == "viewer"


@pytest.mark.anyio
async def test_check_bi_access_multiple_dashboards(db: InMemoryDatabase):
    """Test checking BI access for employee with multiple dashboard access."""
    tool = BICheckAccessTool()
    request = BICheckAccessInput(
        email="jane.doe@vdb.com",
        platform="powerbi"
    )
    
    result = await tool.run(db, request)
    
    assert len(result.accessible_dashboards) == 2
    # Check for Financial dashboard
    financial = [d for d in result.accessible_dashboards if d.dashboard_id == "DASH-FINANCIAL-002"]
    assert len(financial) == 1
    assert financial[0].permission_level == "editor"
    # Check for Executive dashboard
    executive = [d for d in result.accessible_dashboards if d.dashboard_id == "DASH-EXECUTIVE-003"]
    assert len(executive) == 1


@pytest.mark.anyio
async def test_check_bi_access_no_dashboards(db: InMemoryDatabase):
    """Test checking BI access for employee without dashboard access on platform."""
    tool = BICheckAccessTool()
    request = BICheckAccessInput(
        email="john.smith@vdb.com",
        platform="looker"
    )
    
    result = await tool.run(db, request)
    
    assert len(result.accessible_dashboards) == 0


@pytest.mark.anyio
async def test_check_bi_access_employee_not_found(db: InMemoryDatabase):
    """Test checking BI access for non-existent employee."""
    tool = BICheckAccessTool()
    request = BICheckAccessInput(
        email="nonexistent@vdb.com",
        platform="tableau"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_check_bi_access_invalid_platform(db: InMemoryDatabase):
    """Test checking BI access with invalid platform."""
    tool = BICheckAccessTool()
    request = BICheckAccessInput(
        email="john.smith@vdb.com",
        platform="invalid_platform"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Invalid platform" in str(exc_info.value)
