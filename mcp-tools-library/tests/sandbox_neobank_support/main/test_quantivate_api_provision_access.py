"""Tests for Quantivate Compliance - Provision Access Tool."""

import pytest
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.quantivate_api_provision_access import (
    QuantivateProvisionAccessTool,
    QuantivateProvisionAccessInput,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


@pytest.mark.anyio
async def test_provision_quantivate_access_case_manager(db: InMemoryDatabase):
    """Test provisioning Quantivate case manager access."""
    tool = QuantivateProvisionAccessTool()
    request = QuantivateProvisionAccessInput(
        email="john.smith@vdb.com",
        role="case_manager"
    )
    
    result = await tool.run(db, request)
    
    assert result.quantivate_access_id.startswith("QNT-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_quantivate_access_analyst(db: InMemoryDatabase):
    """Test provisioning Quantivate compliance officer access."""
    tool = QuantivateProvisionAccessTool()
    request = QuantivateProvisionAccessInput(
        email="jane.doe@vdb.com",
        role="compliance_officer"
    )
    
    result = await tool.run(db, request)
    
    assert result.quantivate_access_id.startswith("QNT-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_quantivate_access_admin(db: InMemoryDatabase):
    """Test provisioning Quantivate admin access."""
    tool = QuantivateProvisionAccessTool()
    request = QuantivateProvisionAccessInput(
        email="emma.wilson@vdb.com",
        role="admin"
    )
    
    result = await tool.run(db, request)
    
    assert result.quantivate_access_id.startswith("QNT-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_quantivate_access_employee_not_found(db: InMemoryDatabase):
    """Test provisioning Quantivate access for non-existent employee."""
    tool = QuantivateProvisionAccessTool()
    request = QuantivateProvisionAccessInput(
        email="nonexistent@vdb.com",
        role="viewer"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_quantivate_access_duplicate(db: InMemoryDatabase):
    """Test provisioning duplicate Quantivate access."""
    tool = QuantivateProvisionAccessTool()
    request = QuantivateProvisionAccessInput(
        email="john.smith@vdb.com",
        role="case_manager"
    )
    
    # First provision should succeed
    await tool.run(db, request)
    
    # Second provision should fail
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "already has" in str(exc_info.value)
