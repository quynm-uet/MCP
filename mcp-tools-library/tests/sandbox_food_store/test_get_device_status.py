"""Tests for get_device_status tool."""

import os
import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.meraki_api_get_device_status import GetDeviceStatusTool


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
async def test_get_device_status_online(db_with_data):
    """Test getting status of an online device."""
    tool = GetDeviceStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"device_serial": "Q2HP-1234-5678"}
    )

    assert result["device_data"]["id"] == "NET-00000001"
    assert result["device_data"]["device_serial"] == "Q2HP-1234-5678"
    assert result["device_data"]["store_number"] == "STR-00001234"
    assert result["device_data"]["device_type"] == "router"
    assert result["device_data"]["status"] == "online"
    assert result["device_data"]["uptime_hours"] == 720
    assert result["device_data"]["clients_connected"] == 15
    assert result["device_data"]["last_seen"] == "2024-12-15T10:30:00"


@pytest.mark.anyio
async def test_get_device_status_offline(db_with_data):
    """Test getting status of an offline device."""
    tool = GetDeviceStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"device_serial": "Q2HP-2345-6789"}
    )

    assert result["device_data"]["id"] == "NET-00000002"
    assert result["device_data"]["status"] == "offline"
    assert "uptime_hours" not in result["device_data"] or result["device_data"]["uptime_hours"] is None
    assert "clients_connected" not in result["device_data"] or result["device_data"]["clients_connected"] is None


@pytest.mark.anyio
async def test_get_device_status_degraded(db_with_data):
    """Test getting status of a degraded device."""
    tool = GetDeviceStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"device_serial": "Q2HP-3456-7890"}
    )

    assert result["device_data"]["id"] == "NET-00000003"
    assert result["device_data"]["status"] == "degraded"
    assert result["device_data"]["uptime_hours"] == 168
    assert result["device_data"]["clients_connected"] == 5


@pytest.mark.anyio
async def test_get_device_status_not_found(db_with_data):
    """Test error when device is not found."""
    tool = GetDeviceStatusTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {"device_serial": "INVALID-SERIAL"}
        )


@pytest.mark.anyio
async def test_get_device_status_missing_serial(db_with_data):
    """Test error when device_serial is missing."""
    tool = GetDeviceStatusTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {}
        )


@pytest.mark.anyio
async def test_get_device_status_output_fields(db_with_data):
    """Test that all output fields are present."""
    tool = GetDeviceStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"device_serial": "Q2HP-1234-5678"}
    )

    assert "device_data" in result
    device_data = result["device_data"]
    
    assert "id" in device_data
    assert "device_serial" in device_data
    assert "store_number" in device_data
    assert "device_type" in device_data
    assert "status" in device_data
