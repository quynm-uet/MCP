"""Tests for Admin Panel - Provision Access Tool."""

import pytest
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.admin_panel_api_provision_access import (
    AdminPanelProvisionAccessTool,
    AdminPanelProvisionAccessInput,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


@pytest.mark.anyio
async def test_provision_admin_panel_access_read_only(db: InMemoryDatabase):
    """Test successfully provisioning admin panel read-only access."""
    tool = AdminPanelProvisionAccessTool()
    request = AdminPanelProvisionAccessInput(
        email="john.smith@vdb.com",
        access_level="read_only",
        business_justification="Customer support role requires account lookup capability"
    )
    
    result = await tool.run(db, request)
    
    assert result.admin_panel_access_id.startswith("APA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_admin_panel_access_read_write(db: InMemoryDatabase):
    """Test provisioning admin panel read-write access."""
    tool = AdminPanelProvisionAccessTool()
    request = AdminPanelProvisionAccessInput(
        email="david.kim@vdb.com",
        access_level="read_write",
        business_justification="Support manager requires full account management capabilities"
    )
    
    result = await tool.run(db, request)
    
    assert result.admin_panel_access_id.startswith("APA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_admin_panel_access_admin(db: InMemoryDatabase):
    """Test provisioning admin panel admin access."""
    tool = AdminPanelProvisionAccessTool()
    request = AdminPanelProvisionAccessInput(
        email="emma.wilson@vdb.com",
        access_level="admin",
        business_justification="IT Operations lead requires admin access for system management"
    )
    
    result = await tool.run(db, request)
    
    assert result.admin_panel_access_id.startswith("APA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_admin_panel_access_employee_not_found(db: InMemoryDatabase):
    """Test provisioning admin panel access for non-existent employee."""
    tool = AdminPanelProvisionAccessTool()
    request = AdminPanelProvisionAccessInput(
        email="nonexistent@vdb.com",
        access_level="read_only",
        business_justification="Test justification"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_admin_panel_access_duplicate(db: InMemoryDatabase):
    """Test provisioning duplicate admin panel access."""
    tool = AdminPanelProvisionAccessTool()
    request = AdminPanelProvisionAccessInput(
        email="john.smith@vdb.com",
        access_level="read_only",
        business_justification="Initial access request"
    )
    
    # First provision should succeed
    await tool.run(db, request)
    
    # Second provision should fail
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "already has admin panel access" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_admin_panel_access_invalid_level(db: InMemoryDatabase):
    """Test provisioning admin panel access with invalid access level."""
    from pydantic import ValidationError
    
    # Pydantic validates enum before tool.run() is called
    with pytest.raises(ValidationError):
        request = AdminPanelProvisionAccessInput(
            email="john.smith@vdb.com",
            access_level="invalid_level",
            business_justification="Test justification"
        )
