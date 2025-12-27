import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import Delivery
from mcp_tools_library.sandbox_food_store.tools.sap_api_check_delivery_status import (
    CheckDeliveryStatusTool,
    CheckDeliveryStatusInput,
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
    return CheckDeliveryStatusTool()


@pytest.mark.anyio
async def test_check_delivery_status_in_transit(db_with_data, tool):
    """Returns status and ETA for in-transit delivery."""

    request = CheckDeliveryStatusInput(
        tracking_number="777777777777"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["status"] == "in_transit"
    assert result["carrier"] == "FedEx"
    assert result["eta"] is not None
    assert result["last_location"] == "Regional distribution center"


@pytest.mark.anyio
async def test_check_delivery_status_delivered(db_with_data, tool):
    """Delivered orders return actual delivery date as ETA."""

    request = CheckDeliveryStatusInput(
        tracking_number="JD0146000068382999"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["status"] == "delivered"
    assert result["carrier"] == "DHL"
    assert result["eta"] is not None


@pytest.mark.anyio
async def test_check_delivery_status_not_found(db_with_data, tool):
    """Unknown tracking number raises error."""

    request = CheckDeliveryStatusInput(
        tracking_number="TRACKING-NOT-EXIST"
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
