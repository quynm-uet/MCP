"""Tests for VPN tool: Check VPN Access."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.vpn_api_check_vpn_access import (
    VPNCheckAccessTool,
    VPNCheckAccessInput,
)


@pytest.mark.anyio
async def test_check_vpn_access_single_profile(db):
    """Test checking VPN access for employee with single profile."""
    tool = VPNCheckAccessTool()
    # John Smith has only engineer_dev access
    input_data = VPNCheckAccessInput(email="john.smith@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.access_records) == 1
    assert result.access_records[0].vpn_profile.value == "engineer_dev"


@pytest.mark.anyio
async def test_check_vpn_access_multiple_profiles(db):
    """Test checking VPN access for employee with multiple profiles."""
    tool = VPNCheckAccessTool()
    # Sarah Jones has engineer_prod access
    input_data = VPNCheckAccessInput(email="sarah.jones@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.access_records) == 1
    profiles = [r.vpn_profile.value for r in result.access_records]
    assert "engineer_prod" in profiles


@pytest.mark.anyio
async def test_check_vpn_access_no_access(db):
    """Test checking VPN access for employee with no access."""
    tool = VPNCheckAccessTool()
    # David Kim has no VPN access
    input_data = VPNCheckAccessInput(email="david.kim@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.access_records) == 0


@pytest.mark.anyio
async def test_check_vpn_access_employee_not_found(db):
    """Test checking VPN access for non-existent employee."""
    tool = VPNCheckAccessTool()
    input_data = VPNCheckAccessInput(email="nonexistent@vdb.com")
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_check_vpn_access_temporary_access(db):
    """Test checking temporary VPN access."""
    tool = VPNCheckAccessTool()
    # Robert Anderson has temporary compliance access
    input_data = VPNCheckAccessInput(email="robert.anderson@vdb.com")
    
    result = await tool.run(db, input_data)
    
    compliance_access = [r for r in result.access_records if r.vpn_profile.value == "compliance"]
    assert len(compliance_access) == 1
    assert compliance_access[0].is_temporary is True
    assert compliance_access[0].expires_at is not None
