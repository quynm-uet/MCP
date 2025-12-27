"""Tests for VPN tool: Provision VPN Access."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.vpn_api_provision_vpn import (
    VPNProvisionTool,
    VPNProvisionInput,
)
from mcp_tools_library.sandbox_neobank_support.main.models import (
    VPNAccess,
    VPNProfile,
)


@pytest.mark.anyio
async def test_provision_vpn_success(db):
    """Test successful VPN access provisioning."""
    tool = VPNProvisionTool()
    input_data = VPNProvisionInput(
        email="amanda.lee@vdb.com",
        vpn_profile=VPNProfile.ENGINEER_DEV,
        is_temporary=False
    )
    
    result = await tool.run(db, input_data)
    
    assert result.vpn_access_id.startswith("VPN-")
    assert result.granted_at is not None


@pytest.mark.anyio
async def test_provision_vpn_temporary(db):
    """Test temporary VPN access provisioning."""
    tool = VPNProvisionTool()
    input_data = VPNProvisionInput(
        email="maria.garcia@vdb.com",
        vpn_profile=VPNProfile.STANDARD_EMPLOYEE,
        is_temporary=True,
        expires_at="2025-12-24T18:00:00Z"
    )
    
    result = await tool.run(db, input_data)
    
    assert result.vpn_access_id.startswith("VPN-")
    
    # Verify temporary access was created
    all_accesses = db.get_all(VPNAccess)
    new_access = [a for a in all_accesses if a.id == result.vpn_access_id]
    assert len(new_access) == 1
    assert new_access[0].is_temporary is True
    assert new_access[0].expires_at == "2025-12-24T18:00:00Z"


@pytest.mark.anyio
async def test_provision_vpn_employee_not_found(db):
    """Test VPN access provisioning with non-existent employee."""
    tool = VPNProvisionTool()
    input_data = VPNProvisionInput(
        email="nonexistent@vdb.com",
        vpn_profile=VPNProfile.STANDARD_EMPLOYEE
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_provision_vpn_already_has_access(db):
    """Test VPN access provisioning when employee already has access."""
    tool = VPNProvisionTool()
    # Michael Rodriguez already has engineer_prod access
    input_data = VPNProvisionInput(
        email="michael.rodriguez@vdb.com",
        vpn_profile=VPNProfile.ENGINEER_PROD
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "already has active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_provision_vpn_creates_valid_record(db):
    """Test that VPN access provisioning creates a valid record."""
    tool = VPNProvisionTool()
    input_data = VPNProvisionInput(
        email="robert.anderson@vdb.com",
        vpn_profile=VPNProfile.FINANCE,
        is_temporary=True,
        expires_at="2025-12-20T18:00:00Z"
    )
    
    result = await tool.run(db, input_data)
    
    # Verify all fields are properly set
    all_accesses = db.get_all(VPNAccess)
    access = [a for a in all_accesses if a.id == result.vpn_access_id][0]
    
    assert access.vpn_profile == VPNProfile.FINANCE
    assert access.granted_by == "system"
    assert access.is_temporary is True
    assert access.expires_at == "2025-12-20T18:00:00Z"
    assert access.is_active is True
    assert access.revoked_at is None
