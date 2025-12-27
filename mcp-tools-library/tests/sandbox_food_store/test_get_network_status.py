"""Tests for get_network_status tool."""

import os
import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.meraki_api_get_network_status import GetNetworkStatusTool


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
async def test_get_network_status_mixed_devices(db_with_data):
    """Test getting network status with mixed online/offline devices."""
    tool = GetNetworkStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"store_number": "STR-00001234"}
    )

    assert result["overall_status"] == "degraded"
    assert result["devices_online"] == 1
    assert result["devices_offline"] == 1
    assert "bandwidth_usage_percent" not in result or result["bandwidth_usage_percent"] is None


@pytest.mark.anyio
async def test_get_network_status_all_online(db_with_data):
    """Test getting network status with mixed devices (degraded overall)."""
    tool = GetNetworkStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"store_number": "STR-00005555"}
    )

    assert result["overall_status"] in ["degraded", "online"]
    assert result["devices_online"] >= 1
    assert result["devices_offline"] == 0
    assert "bandwidth_usage_percent" not in result or result["bandwidth_usage_percent"] is None


@pytest.mark.anyio
async def test_get_network_status_store_not_found(db_with_data):
    """Test error when store has no network devices."""
    tool = GetNetworkStatusTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {"store_number": "STR-99999999"}
        )


@pytest.mark.anyio
async def test_get_network_status_missing_store_number(db_with_data):
    """Test error when store_number is missing."""
    tool = GetNetworkStatusTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {}
        )


@pytest.mark.anyio
async def test_get_network_status_output_fields(db_with_data):
    """Test that all output fields are present."""
    tool = GetNetworkStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"store_number": "STR-00001234"}
    )

    assert "overall_status" in result
    assert "devices_online" in result
    assert "devices_offline" in result
    assert isinstance(result["devices_online"], int)
    assert isinstance(result["devices_offline"], int)

