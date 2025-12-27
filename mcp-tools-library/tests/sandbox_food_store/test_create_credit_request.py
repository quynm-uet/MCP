from decimal import Decimal
import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import Delivery
from mcp_tools_library.sandbox_food_store.tools.sap_api_create_credit_request import (
    CreateCreditRequestTool,
    CreateCreditRequestInput,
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
    return CreateCreditRequestTool()


@pytest.mark.anyio
async def test_create_credit_request_success(db_with_data, tool):
    """Creates credit request and updates delivery record."""

    request = CreateCreditRequestInput(
        po_number="PO-00010002",
        reason="damaged_product",
        line_items=[
            {
                "sku": "SKU-ESPRESSO-BEANS-5LB",
                "quantity": 2,
                "reason": "damaged",
            }
        ],
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "credit_memo_id" in result
    assert result["credit_amount"] is not None

    deliveries = db_with_data.get_all(Delivery)
    delivery = next(d for d in deliveries if d.po_number == "PO-00010002")

    assert delivery.credit_requested is True
    assert delivery.credit_amount == Decimal(result["credit_amount"])
    assert delivery.issue_type == request.reason


@pytest.mark.anyio
async def test_create_credit_request_po_not_found(db_with_data, tool):
    """Unknown PO raises error."""

    request = CreateCreditRequestInput(
        po_number="PO-NOT-EXIST",
        reason="damaged_product",
        line_items=[
            {
                "sku": "SKU-001",
                "quantity": 1,
                "reason": "damaged",
            }
        ],
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
