"""Tests for BI Platform - Get Dashboard Details Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.bi_platform_api_get_dashboard_details import (
    BIGetDashboardDetailsTool,
    BIGetDashboardDetailsInput,
)


@pytest.mark.anyio
async def test_get_dashboard_details_marketing(db: InMemoryDatabase):
    """Test getting details for marketing dashboard."""
    tool = BIGetDashboardDetailsTool()
    request = BIGetDashboardDetailsInput(
        dashboard_id="DASH-MARKETING-001"
    )
    
    result = await tool.run(db, request)
    
    assert result.dashboard_id == "DASH-MARKETING-001"
    assert result.name == "Marketing Dashboard"
    assert result.platform == "tableau"
    assert "CRM" in result.data_sources
    assert "Google Analytics" in result.data_sources
    assert result.data_sensitivity == "internal"


@pytest.mark.anyio
async def test_get_dashboard_details_financial(db: InMemoryDatabase):
    """Test getting details for financial dashboard."""
    tool = BIGetDashboardDetailsTool()
    request = BIGetDashboardDetailsInput(
        dashboard_id="DASH-FINANCIAL-002"
    )
    
    result = await tool.run(db, request)
    
    assert result.dashboard_id == "DASH-FINANCIAL-002"
    assert result.name == "Financial Dashboard"
    assert result.platform == "powerbi"
    assert "Core Banking" in result.data_sources
    assert "Transaction DB" in result.data_sources
    assert result.data_sensitivity == "confidential"


@pytest.mark.anyio
async def test_get_dashboard_details_executive(db: InMemoryDatabase):
    """Test getting details for executive KPI dashboard."""
    tool = BIGetDashboardDetailsTool()
    request = BIGetDashboardDetailsInput(
        dashboard_id="DASH-EXECUTIVE-003"
    )
    
    result = await tool.run(db, request)
    
    assert result.dashboard_id == "DASH-EXECUTIVE-003"
    assert result.name == "Executive KPI Dashboard"
    assert result.platform == "powerbi"
    assert result.data_sensitivity == "compliance_restricted"


@pytest.mark.anyio
async def test_get_dashboard_details_product_analytics(db: InMemoryDatabase):
    """Test getting details for product analytics dashboard."""
    tool = BIGetDashboardDetailsTool()
    request = BIGetDashboardDetailsInput(
        dashboard_id="DASH-PRODUCT-004"
    )
    
    result = await tool.run(db, request)
    
    assert result.dashboard_id == "DASH-PRODUCT-004"
    assert result.name == "Product Analytics Dashboard"
    assert result.platform == "looker"
    assert "User Events" in result.data_sources
    assert "Feature Usage DB" in result.data_sources


@pytest.mark.anyio
async def test_get_dashboard_details_not_found(db: InMemoryDatabase):
    """Test getting details for non-existent dashboard."""
    tool = BIGetDashboardDetailsTool()
    request = BIGetDashboardDetailsInput(
        dashboard_id="DASH-NONEXISTENT-999"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Dashboard not found" in str(exc_info.value)
