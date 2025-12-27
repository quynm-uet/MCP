import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import DeviceInventory, DeviceCategory
from mcp_tools_library.sandbox_telecom_support.main.tools.device_get_device_inventory import (
    GetDeviceInventoryTool,
    GetDeviceInventoryInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[3]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_telecom_support"
        / "main"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_telecom_support": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    return GetDeviceInventoryTool()


@pytest.mark.anyio
async def test_get_all_inventory(db_with_data, tool):
    request = GetDeviceInventoryInput()
    result = await tool.run_with_validation(db_with_data, request)

    assert "inventory_items" in result
    assert len(result["inventory_items"]) >= 5


@pytest.mark.anyio
async def test_filter_by_device_model(db_with_data, tool):
    request = GetDeviceInventoryInput(
        device_model="iPhone 14"
    )
    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["inventory_items"]) == 1
    assert result["inventory_items"][0]["device_model"] == "iPhone 14"


@pytest.mark.anyio
async def test_filter_by_device_category(db_with_data, tool):
    request = GetDeviceInventoryInput(
        device_category=DeviceCategory.tablet
    )
    result = await tool.run_with_validation(db_with_data, request)

    assert all(
        item["device_category"] == "Tablet"
        for item in result["inventory_items"]
    )


@pytest.mark.anyio
async def test_filter_by_is_active(db_with_data, tool):
    request = GetDeviceInventoryInput(
        is_active=True
    )
    result = await tool.run_with_validation(db_with_data, request)

    assert all(
        item["is_active"] is True
        for item in result["inventory_items"]
    )


@pytest.mark.anyio
async def test_combined_filters(db_with_data, tool):
    request = GetDeviceInventoryInput(
        device_category=DeviceCategory.smartphone,
        is_active=True,
    )
    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["inventory_items"]) > 0
    for item in result["inventory_items"]:
        assert item["device_category"] == "Smartphone"
        assert item["is_active"] is True


@pytest.mark.anyio
async def test_inventory_sorted_by_model(db_with_data, tool):
    request = GetDeviceInventoryInput()
    result = await tool.run_with_validation(db_with_data, request)

    models = [i["device_model"] for i in result["inventory_items"]]
    assert models == sorted(models)


@pytest.mark.anyio
async def test_inventory_does_not_modify_database(db_with_data, tool):
    before = db_with_data.get_all(DeviceInventory)

    request = GetDeviceInventoryInput()
    await tool.run_with_validation(db_with_data, request)

    after = db_with_data.get_all(DeviceInventory)
    assert before == after
