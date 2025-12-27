"""Tests for BI Platform - Provision Dashboard Access Tool."""

import pytest
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.bi_platform_api_provision_dashboard_access import (
    BIProvisionDashboardAccessTool,
    BIProvisionDashboardAccessInput,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


@pytest.mark.anyio
async def test_provision_bi_dashboard_access_viewer(db: InMemoryDatabase):
    """Test provisioning BI dashboard viewer access."""
    tool = BIProvisionDashboardAccessTool()
    request = BIProvisionDashboardAccessInput(
        email="john.smith@vdb.com",
        platform="looker",
        dashboard_id="DASH-PRODUCT-004",
        permission_level="viewer"
    )
    
    result = await tool.run(db, request)
    
    assert result.bi_access_id.startswith("BIA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_bi_dashboard_access_editor(db: InMemoryDatabase):
    """Test provisioning BI dashboard editor access."""
    tool = BIProvisionDashboardAccessTool()
    request = BIProvisionDashboardAccessInput(
        email="jane.doe@vdb.com",
        platform="looker",
        dashboard_id="DASH-PRODUCT-004",
        permission_level="editor"
    )
    
    result = await tool.run(db, request)
    
    assert result.bi_access_id.startswith("BIA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_bi_dashboard_access_employee_not_found(db: InMemoryDatabase):
    """Test provisioning BI dashboard access for non-existent employee."""
    tool = BIProvisionDashboardAccessTool()
    request = BIProvisionDashboardAccessInput(
        email="nonexistent@vdb.com",
        platform="tableau",
        dashboard_id="DASH-MARKETING-001",
        permission_level="viewer"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_bi_dashboard_access_dashboard_not_found(db: InMemoryDatabase):
    """Test provisioning BI dashboard access for non-existent dashboard."""
    tool = BIProvisionDashboardAccessTool()
    request = BIProvisionDashboardAccessInput(
        email="john.smith@vdb.com",
        platform="tableau",
        dashboard_id="DASH-NONEXISTENT-999",
        permission_level="viewer"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Dashboard not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_bi_dashboard_access_wrong_platform(db: InMemoryDatabase):
    """Test provisioning access to dashboard on wrong platform."""
    tool = BIProvisionDashboardAccessTool()
    request = BIProvisionDashboardAccessInput(
        email="john.smith@vdb.com",
        platform="powerbi",  # Dashboard is on looker
        dashboard_id="DASH-PRODUCT-004",
        permission_level="viewer"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "is on platform" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_bi_dashboard_access_duplicate(db: InMemoryDatabase):
    """Test provisioning duplicate BI dashboard access."""
    tool = BIProvisionDashboardAccessTool()
    request = BIProvisionDashboardAccessInput(
        email="john.smith@vdb.com",
        platform="looker",
        dashboard_id="DASH-OPERATIONS-005",
        permission_level="viewer"
    )
    
    # First provision should succeed
    await tool.run(db, request)
    
    # Second provision should fail
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "already has active access" in str(exc_info.value)
