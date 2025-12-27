import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.sap_api_get_store_inventory import (
    GetStoreInventoryTool,
    GetStoreInventoryInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[2]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        },
    )


@pytest.fixture
def tool():
    return GetStoreInventoryTool()


@pytest.mark.anyio
async def test_get_store_inventory_success(db_with_data, tool):
    """Returns all inventory items for a store."""

    request = GetStoreInventoryInput(store_number="STR-00001234")
    result = await tool.run_with_validation(db_with_data, request)

    inventory = result["inventory_items"]

    assert isinstance(inventory, list)
    assert len(inventory) >= 1

    item = inventory[0]
    assert item["store_number"] == "STR-00001234"
    assert "product_sku" in item
    assert "current_quantity" in item


@pytest.mark.anyio
async def test_get_store_inventory_with_sku_filter(db_with_data, tool):
    """Returns inventory filtered by product_sku."""

    request = GetStoreInventoryInput(
        store_number="STR-00001234",
        product_sku="SKU-ESPRESSO-BEANS-5LB",
    )

    result = await tool.run_with_validation(db_with_data, request)
    inventory = result["inventory_items"]

    assert inventory, "Expected at least one inventory item"

    for item in inventory:
        assert item["store_number"] == "STR-00001234"
        assert item["product_sku"] == "SKU-ESPRESSO-BEANS-5LB"


@pytest.mark.anyio
async def test_get_store_inventory_store_not_found(db_with_data, tool):
    """Raises error when store does not exist."""

    request = GetStoreInventoryInput(store_number="STR-NOT-EXIST")

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
