import pathlib
import pytest
import re
from datetime import datetime, timezone

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import Delivery
from mcp_tools_library.sandbox_food_store.tools.sap_api_create_emergency_order import (
    CreateEmergencyOrderTool,
    CreateEmergencyOrderInput,
    FIXED_CURRENT_TIME,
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
    return CreateEmergencyOrderTool()


@pytest.mark.anyio
async def test_create_emergency_order_success(db_with_data, tool):
    """Creates emergency PO and inserts new delivery."""

    before = db_with_data.get_all(Delivery)
    before_count = len(before)

    request = CreateEmergencyOrderInput(
        store_number="STR-00001234",
        priority="critical",
        items=[
            {
                "sku": "SKU-ESPRESSO-BEANS-5LB",
                "quantity": 10,
            }
        ],
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "po_number" in result
    assert re.match(r"PO-\d{8}", result["po_number"])

    assert "scheduled_delivery" in result
    scheduled_dt = datetime.fromisoformat(result["scheduled_delivery"])

    assert scheduled_dt > FIXED_CURRENT_TIME

    after = db_with_data.get_all(Delivery)
    assert len(after) == before_count + 1

    new_delivery = next(
        d for d in after if d.po_number == result["po_number"]
    )

    assert new_delivery.store_number == "STR-00001234"
    assert new_delivery.status == "scheduled"
    assert new_delivery.credit_requested is False
    assert new_delivery.total_items == 10


@pytest.mark.anyio
async def test_create_emergency_order_store_not_found(db_with_data, tool):
    """Unknown store raises error."""

    request = CreateEmergencyOrderInput(
        store_number="STR-NOT-EXIST",
        priority="critical",
        items=[
            {
                "sku": "SKU-001",
                "quantity": 1,
            }
        ],
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
