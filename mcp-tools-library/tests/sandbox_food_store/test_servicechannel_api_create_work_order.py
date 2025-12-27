import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.servicechannel_api_create_work_order import (
    CreateWorkOrderTool,
    CreateWorkOrderInput,
)
from mcp_tools_library.sandbox_food_store.models import (
    Vendor,
    WorkOrder,
    WorkOrderPriority,
    WorkOrderType,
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
    return CreateWorkOrderTool()


@pytest.mark.anyio
async def test_create_work_order_success(db_with_data, tool):
    vendor = next(iter(db_with_data.get_all(Vendor)))

    request = CreateWorkOrderInput(
        store_number="STR-00001234",
        store_id="001Xx000003ABC1",
        vendor_id=vendor.id,
        case_id="500Xx000004ABC1",
        priority=WorkOrderPriority.URGENT,
        work_type=WorkOrderType.REPAIR,
        description="Espresso machine failure",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["work_order_id"].startswith("WO-")
    assert result["status"] == "New"

    work_orders = db_with_data.get_all(WorkOrder)
    assert any(wo.id == result["work_order_id"] for wo in work_orders)


@pytest.mark.anyio
async def test_create_work_order_vendor_not_found(db_with_data, tool):
    request = CreateWorkOrderInput(
        store_number="STR-00001234",
        store_id="001Xx000003ABC1",
        vendor_id="VND-NOT-EXIST",
        case_id="500Xx000004ABC1",
        priority=WorkOrderPriority.STANDARD,
        work_type=WorkOrderType.REPAIR,
        description="Test",
    )

    with pytest.raises(tool.ExecutionError, match="Vendor"):
        await tool.run_with_validation(db_with_data, request)
