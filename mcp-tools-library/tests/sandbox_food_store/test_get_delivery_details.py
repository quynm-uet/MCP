import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.sap_api_get_delivery_details import (
    GetDeliveryDetailsTool,
    GetDeliveryDetailsInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).parents[2]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        }
    )


@pytest.fixture
def tool():
    return GetDeliveryDetailsTool()


@pytest.mark.anyio
async def test_get_delivery_details_success(db_with_data, tool):
    """Should return full delivery record for an existing PO number."""

    request = GetDeliveryDetailsInput(po_number="PO-00010001")
    result = await tool.run_with_validation(db_with_data, request)

    delivery = result["delivery_data"]

    assert delivery["po_number"] == "PO-00010001"
    assert delivery["store_number"] == "STR-00001234"
    assert delivery["status"] == "scheduled"
    assert delivery["total_items"] == 20
    assert delivery["credit_requested"] is False


@pytest.mark.anyio
async def test_get_delivery_details_not_found(db_with_data, tool):
    request = GetDeliveryDetailsInput(po_number="PO-NOT-EXIST")

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
