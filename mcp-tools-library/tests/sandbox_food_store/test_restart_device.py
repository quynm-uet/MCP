"""Tests for restart_device tool."""

import os
import pytest

from mcp_core import InMemoryDatabase, Tool
from mcp_tools_library.sandbox_food_store.models import NetworkDevice, NetworkDeviceStatus
from mcp_tools_library.sandbox_food_store.tools.meraki_api_restart_device import RestartDeviceTool


@pytest.fixture
def db_with_data():
    """Load database from initial_data files."""
    data_dir = os.path.join(
        os.path.dirname(__file__),
        "../../src/mcp_tools_library/sandbox_food_store/initial_data"
    )
    db = InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (data_dir, "mcp_tools_library.sandbox_food_store.models")
        }
    )
    return db


@pytest.mark.anyio
async def test_restart_device_success_online(db_with_data):
    """Test successfully restarting an online device."""
    tool = RestartDeviceTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"device_serial": "Q2HP-1234-5678"}
    )
    
    # Verify response
    assert result["success"] is True
    assert result["estimated_downtime_minutes"] == 4
    
    # Verify device status was updated
    all_devices = db_with_data.get_all(NetworkDevice)
    device = next(d for d in all_devices if d.device_serial == "Q2HP-1234-5678")
    assert device.status == NetworkDeviceStatus.OFFLINE
    assert device.uptime_hours is None
    assert device.clients_connected is None


@pytest.mark.anyio
async def test_restart_device_success_degraded(db_with_data):
    """Test successfully restarting a degraded device."""
    tool = RestartDeviceTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"device_serial": "Q2HP-3456-7890"}
    )
    
    # Verify response
    assert result["success"] is True
    assert result["estimated_downtime_minutes"] == 4
    
    # Verify device status was updated
    all_devices = db_with_data.get_all(NetworkDevice)
    device = next(d for d in all_devices if d.device_serial == "Q2HP-3456-7890")
    assert device.status == NetworkDeviceStatus.OFFLINE


@pytest.mark.anyio
async def test_restart_device_not_found(db_with_data):
    """Test error when device is not found."""
    tool = RestartDeviceTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {"device_serial": "INVALID-SERIAL"}
        )


@pytest.mark.anyio
async def test_restart_device_already_offline(db_with_data):
    """Test error when device is already offline."""
    tool = RestartDeviceTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {"device_serial": "Q2HP-2345-6789"}
        )


@pytest.mark.anyio
async def test_restart_device_missing_serial(db_with_data):
    """Test error when device_serial is missing."""
    tool = RestartDeviceTool()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {}
        )


@pytest.mark.anyio
async def test_restart_device_output_fields(db_with_data):
    """Test that all output fields are present."""
    tool = RestartDeviceTool()
    
    result = await tool.run_with_validation(
        db_with_data,
        {"device_serial": "Q2HP-1234-5678"}
    )
    
    assert "success" in result
    assert "estimated_downtime_minutes" in result
    assert isinstance(result["success"], bool)
    assert isinstance(result["estimated_downtime_minutes"], int)

