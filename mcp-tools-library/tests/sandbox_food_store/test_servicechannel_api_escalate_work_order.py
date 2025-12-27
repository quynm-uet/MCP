import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.servicechannel_api_escalate_work_order import (
    EscalateWorkOrderTool,
    EscalateWorkOrderInput,
)
from mcp_tools_library.sandbox_food_store.models import (
    WorkOrder,
    WorkOrderPriority,
    WorkOrderStatus,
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
    return EscalateWorkOrderTool()


@pytest.mark.anyio
async def test_escalate_work_order_success(db_with_data, tool):
    work_order = next(iter(db_with_data.get_all(WorkOrder)))
    work_order.status = WorkOrderStatus.IN_PROGRESS

    request = EscalateWorkOrderInput(
        work_order_id=work_order.id,
        escalation_reason="Store down",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["success"] is True
    assert result["new_priority"] == WorkOrderPriority.EMERGENCY

    updated = db_with_data.get_by_id(WorkOrder, work_order.id)
    assert updated.priority == WorkOrderPriority.EMERGENCY


@pytest.mark.anyio
async def test_escalate_work_order_completed(db_with_data, tool):
    work_order = next(iter(db_with_data.get_all(WorkOrder)))
    work_order.status = WorkOrderStatus.COMPLETED

    request = EscalateWorkOrderInput(
        work_order_id=work_order.id,
        escalation_reason="Too late",
    )

    with pytest.raises(tool.ExecutionError, match="completed"):
        await tool.run_with_validation(db_with_data, request)
