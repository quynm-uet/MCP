"""Tests for Actimize AML Platform - Provision Access Tool."""

import pytest
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.actimize_api_provision_access import (
    ActimizeProvisionAccessTool,
    ActimizeProvisionAccessInput,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


@pytest.mark.anyio
async def test_provision_actimize_access_success(db: InMemoryDatabase):
    """Test successfully provisioning Actimize access."""
    tool = ActimizeProvisionAccessTool()
    request = ActimizeProvisionAccessInput(
        email="john.smith@vdb.com",
        access_level="analyst"
    )
    
    result = await tool.run(db, request)
    
    assert result.actimize_access_id.startswith("ACT-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_actimize_access_investigator(db: InMemoryDatabase):
    """Test provisioning Actimize investigator access."""
    tool = ActimizeProvisionAccessTool()
    request = ActimizeProvisionAccessInput(
        email="david.kim@vdb.com",
        access_level="investigator"
    )
    
    result = await tool.run(db, request)
    
    assert result.actimize_access_id.startswith("ACT-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_actimize_access_admin(db: InMemoryDatabase):
    """Test provisioning Actimize admin access."""
    tool = ActimizeProvisionAccessTool()
    request = ActimizeProvisionAccessInput(
        email="emma.wilson@vdb.com",
        access_level="admin"
    )
    
    result = await tool.run(db, request)
    
    assert result.actimize_access_id.startswith("ACT-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_actimize_access_employee_not_found(db: InMemoryDatabase):
    """Test provisioning Actimize access for non-existent employee."""
    tool = ActimizeProvisionAccessTool()
    request = ActimizeProvisionAccessInput(
        email="nonexistent@vdb.com",
        access_level="analyst"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_actimize_access_invalid_level(db: InMemoryDatabase):
    """Test provisioning Actimize access with invalid access level."""
    from pydantic import ValidationError
    
    # Pydantic validates enum before tool.run() is called
    with pytest.raises(ValidationError) as exc_info:
        request = ActimizeProvisionAccessInput(
            email="john.smith@vdb.com",
            access_level="invalid_role"
        )
    
    assert "analyst" in str(exc_info.value) or "investigator" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_actimize_access_duplicate(db: InMemoryDatabase):
    """Test provisioning duplicate Actimize access."""
    tool = ActimizeProvisionAccessTool()
    request = ActimizeProvisionAccessInput(
        email="john.smith@vdb.com",
        access_level="analyst"
    )
    
    # First provision should succeed
    await tool.run(db, request)
    
    # Second provision should fail
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "already has Actimize access" in str(exc_info.value)
