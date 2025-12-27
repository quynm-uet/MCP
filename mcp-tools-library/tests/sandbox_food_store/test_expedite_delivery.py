import pathlib
import pytest
from datetime import datetime

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import Delivery
from mcp_tools_library.sandbox_food_store.tools.sap_api_expedite_delivery import (
    ExpediteDeliveryTool,
    ExpediteDeliveryInput,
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

    assert data_dir.exists()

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
    return ExpediteDeliveryTool()


@pytest.mark.anyio
async def test_expedite_delivery_success(db_with_data, tool):
    request = ExpediteDeliveryInput(
        po_number="PO-00010001",
        reason="Critical stock shortage",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["success"] is True
    assert result["new_eta"] is not None

    original = datetime.fromisoformat(result["original_eta"])
    new = datetime.fromisoformat(result["new_eta"])

    assert new < original

    delivery = next(
        d for d in db_with_data.get_all(Delivery)
        if d.po_number == "PO-00010001"
    )

    assert delivery.scheduled_date == new


@pytest.mark.anyio
async def test_expedite_delivery_in_transit_soft_fail(db_with_data, tool):
    request = ExpediteDeliveryInput(
        po_number="PO-00010002",
        reason="Store outage",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["success"] is False
    assert result["reason"] == "already_in_transit"


@pytest.mark.anyio
async def test_expedite_delivery_delivered_error(db_with_data, tool):
    request = ExpediteDeliveryInput(
        po_number="PO-00010003",
        reason="Too late",
    )

    with pytest.raises(tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_expedite_delivery_not_found(db_with_data, tool):
    request = ExpediteDeliveryInput(
        po_number="PO-NOT-EXIST",
        reason="Whatever",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
