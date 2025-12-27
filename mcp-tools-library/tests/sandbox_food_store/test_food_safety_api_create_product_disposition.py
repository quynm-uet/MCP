import pathlib
import pytest
from decimal import Decimal

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.food_safety_api_create_product_disposition import (
    CreateProductDispositionTool,
    CreateProductDispositionInput,
)
from mcp_tools_library.sandbox_food_store.models import ProductDisposition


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
    return CreateProductDispositionTool()


@pytest.mark.anyio
async def test_create_product_disposition_success(db_with_data, tool):
    """Successfully creates a product disposition record."""

    request = CreateProductDispositionInput(
        store_number="STR-00001234",
        case_id="CASE-0001",
        products="Dairy products, sandwiches",
        reason="Temperature deviation >4 hours",
        quantity=25,
        estimated_value=Decimal("150.00"),
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["disposition_id"].startswith("DISP-")
    assert isinstance(result["disposition_date"], str)

    records = db_with_data.get_all(ProductDisposition)
    created = next(
        d for d in records if d.id == result["disposition_id"]
    )

    assert created.store_number == request.store_number
    assert created.case_id == request.case_id
    assert created.products_disposed == request.products
    assert created.reason == request.reason
    assert created.quantity == request.quantity
    assert created.estimated_value == request.estimated_value


@pytest.mark.anyio
async def test_create_product_disposition_without_optional_fields(db_with_data, tool):
    """Creates disposition without optional fields."""

    request = CreateProductDispositionInput(
        store_number="STR-00001234",
        products="Frozen meals",
        reason="Freezer failure",
        quantity=10,
    )

    result = await tool.run_with_validation(db_with_data, request)

    records = db_with_data.get_all(ProductDisposition)
    created = next(
        d for d in records if d.id == result["disposition_id"]
    )

    assert created.case_id is None
    assert created.estimated_value is None
