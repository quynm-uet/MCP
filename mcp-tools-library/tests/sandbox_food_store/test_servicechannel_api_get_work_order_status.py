import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.servicechannel_api_get_work_order_status import (
    GetWorkOrderStatusTool,
    GetWorkOrderStatusInput,
)
from mcp_tools_library.sandbox_food_store.models import WorkOrder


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
    return GetWorkOrderStatusTool()


@pytest.mark.anyio
async def test_get_work_order_status_success(db_with_data, tool):
    """Successfully retrieves work order status by work order ID."""

    work_order = db_with_data.get_all(WorkOrder)[0]

    request = GetWorkOrderStatusInput(
        work_order_id=work_order.id,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "work_order_data" in result
    assert result["work_order_data"]["id"] == work_order.id
    assert result["work_order_data"]["status"] == work_order.status
    assert result["work_order_data"]["priority"] == work_order.priority
    assert result["work_order_data"]["work_type"] == work_order.work_type


@pytest.mark.anyio
async def test_get_work_order_status_not_found(db_with_data, tool):
    """Fails when work order does not exist."""

    request = GetWorkOrderStatusInput(
        work_order_id="WO-99999999",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
