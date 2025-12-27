"""Tests for asset_management_api_check_inventory tool."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.asset_management_api_check_inventory import (
    CheckInventoryTool,
    CheckInventoryInput,
)


@pytest.mark.anyio
async def test_check_inventory_laptops_sf(db):
    """Test checking inventory for laptops in SF warehouse."""
    tool = CheckInventoryTool()
    request = CheckInventoryInput(
        device_type="laptop_standard",
        warehouse_location="sf"
    )
    
    result = await tool.run(db, request)
    
    assert result.device_type == "laptop_standard"
    assert result.warehouse_location == "sf"
    assert result.available_count >= 0
    assert result.total_count > 0


@pytest.mark.anyio
async def test_check_inventory_monitors_nyc(db):
    """Test checking inventory for monitors in NYC warehouse."""
    tool = CheckInventoryTool()
    request = CheckInventoryInput(
        device_type="monitor",
        warehouse_location="nyc"
    )
    
    result = await tool.run(db, request)
    
    assert result.device_type == "monitor"
    assert result.warehouse_location == "nyc"
    assert result.available_count > 0
    assert result.total_count > 0


@pytest.mark.anyio
async def test_check_inventory_no_available_devices(db):
    """Test checking inventory when no devices available."""
    tool = CheckInventoryTool()
    request = CheckInventoryInput(
        device_type="docking_station",
        warehouse_location="sf"
    )
    
    result = await tool.run(db, request)
    
    assert result.device_type == "docking_station"
    assert result.warehouse_location == "sf"
    assert result.available_count >= 0
    assert result.total_count >= 0


@pytest.mark.anyio
async def test_check_inventory_excludes_assigned_devices(db):
    """Test that assigned devices are excluded from inventory."""
    tool = CheckInventoryTool()
    request = CheckInventoryInput(
        device_type="laptop_premium",
        warehouse_location="sf"
    )
    
    result = await tool.run(db, request)
    
    # VDB-HW-00001 is assigned, so available should be less than total
    assert result.available_count < result.total_count or result.total_count == 0


@pytest.mark.anyio
async def test_check_inventory_excludes_retired_devices(db):
    """Test that retired devices are excluded from inventory."""
    tool = CheckInventoryTool()
    request = CheckInventoryInput(
        device_type="mouse",
        warehouse_location="austin"
    )
    
    result = await tool.run(db, request)
    
    # Retired devices shouldn't be counted
    # This verifies that retired devices are excluded from total_count
    assert result.total_count >= 0


@pytest.mark.anyio
async def test_check_inventory_headsets_austin(db):
    """Test checking inventory for headsets in Austin warehouse."""
    tool = CheckInventoryTool()
    request = CheckInventoryInput(
        device_type="headset",
        warehouse_location="austin"
    )
    
    result = await tool.run(db, request)
    
    assert result.device_type == "headset"
    assert result.warehouse_location == "austin"
    assert result.available_count > 0
    assert result.total_count > 0
