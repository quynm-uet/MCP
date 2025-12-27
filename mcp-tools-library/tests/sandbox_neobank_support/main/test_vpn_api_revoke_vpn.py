"""Tests for VPN tool: Revoke VPN Access."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.vpn_api_revoke_vpn import (
    VPNRevokeTool,
    VPNRevokeInput,
)
from mcp_tools_library.sandbox_neobank_support.main.models import (
    VPNProfile,
)


@pytest.mark.anyio
async def test_revoke_vpn_success(db):
    """Test successful VPN access revocation."""
    tool = VPNRevokeTool()
    # Sarah Jones has engineer_prod access
    input_data = VPNRevokeInput(
        email="sarah.jones@vdb.com",
        vpn_profile=VPNProfile.ENGINEER_PROD
    )
    
    result = await tool.run(db, input_data)
    
    assert result.revoked is True
    assert result.revoked_at is not None


@pytest.mark.anyio
async def test_revoke_vpn_no_active_access(db):
    """Test revoking VPN access when no active access exists."""
    tool = VPNRevokeTool()
    # Maria Garcia has no VPN access
    input_data = VPNRevokeInput(
        email="maria.garcia@vdb.com",
        vpn_profile=VPNProfile.STANDARD_EMPLOYEE
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "no active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_vpn_profile_not_found(db):
    """Test revoking VPN access for profile employee doesn't have."""
    tool = VPNRevokeTool()
    # John Smith has engineer_dev but not engineer_prod
    input_data = VPNRevokeInput(
        email="john.smith@vdb.com",
        vpn_profile=VPNProfile.ENGINEER_PROD
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "no active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_vpn_employee_not_found(db):
    """Test revoking VPN access for non-existent employee."""
    tool = VPNRevokeTool()
    input_data = VPNRevokeInput(
        email="nonexistent@vdb.com",
        vpn_profile=VPNProfile.STANDARD_EMPLOYEE
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_vpn_idempotent(db):
    """Test that revoke_vpn handles already revoked access gracefully."""
    tool = VPNRevokeTool()
    # Alex Taylor has already revoked standard_employee access
    input_data = VPNRevokeInput(
        email="alex.taylor@vdb.com",
        vpn_profile=VPNProfile.STANDARD_EMPLOYEE
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "no active access" in str(exc_info.value).lower()
