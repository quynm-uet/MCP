import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.sap_api_get_delivery_schedule import (
    GetDeliveryScheduleTool,
    GetDeliveryScheduleInput,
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
    return GetDeliveryScheduleTool()


@pytest.mark.anyio
async def test_get_delivery_schedule_success(db_with_data, tool):
    """Returns upcoming deliveries for an existing store."""

    request = GetDeliveryScheduleInput(
        store_number="STR-00001234"
    )

    result = await tool.run_with_validation(db_with_data, request)

    deliveries = result["deliveries"]

    assert isinstance(deliveries, list)
    assert len(deliveries) >= 1

    first = deliveries[0]
    assert "po_number" in first
    assert "scheduled_date" in first
    assert "status" in first
    assert "carrier" in first
    assert "total_items" in first


@pytest.mark.anyio
async def test_get_delivery_schedule_empty(db_with_data, tool):
    """
    Store exists but has no upcoming deliveries
    (only delivered / cancelled in data).
    """

    request = GetDeliveryScheduleInput(
        store_number="STR-00009999"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["deliveries"] == []


@pytest.mark.anyio
async def test_get_delivery_schedule_store_not_found(db_with_data, tool):
    """Non-existent store raises error."""

    request = GetDeliveryScheduleInput(
        store_number="STR-NOT-EXIST"
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
