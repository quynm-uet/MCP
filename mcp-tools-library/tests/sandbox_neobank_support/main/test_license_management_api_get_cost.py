"""Tests for license_management_api_get_cost tool."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.license_management_api_get_cost import (
    LicenseGetCostTool,
    LicenseGetCostInput,
)
from mcp_tools_library.sandbox_neobank_support.main.models import LicenseType


@pytest.mark.anyio
async def test_get_cost_with_price(db):
    """Test getting cost for paid software."""
    tool = LicenseGetCostTool()
    request = LicenseGetCostInput(software_name="Tableau")

    result = await tool.run(db, request)
    
    assert result.annual_cost_per_license == 840
    assert result.license_type == LicenseType.STANDARD


@pytest.mark.anyio
async def test_get_cost_free_software(db):
    """Test getting cost for free/bundled software."""
    tool = LicenseGetCostTool()
    request = LicenseGetCostInput(software_name="Salesforce")

    result = await tool.run(db, request)
    
    assert result.annual_cost_per_license is None
    assert result.license_type == LicenseType.UNLIMITED


@pytest.mark.anyio
async def test_get_cost_expensive_license(db):
    """Test getting cost for expensive software."""
    tool = LicenseGetCostTool()
    request = LicenseGetCostInput(software_name="Snowflake")

    result = await tool.run(db, request)
    
    assert result.annual_cost_per_license == 2400
    assert result.license_type == LicenseType.ENTERPRISE


@pytest.mark.anyio
async def test_get_cost_case_insensitive(db):
    """Test that software name matching is case-insensitive."""
    tool = LicenseGetCostTool()
    request = LicenseGetCostInput(software_name="TABLEAU")

    result = await tool.run(db, request)
    
    assert result.annual_cost_per_license == 840
    assert result.license_type == LicenseType.STANDARD


@pytest.mark.anyio
async def test_get_cost_not_found(db):
    """Test error when software not found."""
    tool = LicenseGetCostTool()
    request = LicenseGetCostInput(software_name="NonExistentSoftware")

    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Software not found" in str(exc_info.value)
