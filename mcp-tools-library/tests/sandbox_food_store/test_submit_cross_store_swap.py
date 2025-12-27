import pathlib
import pytest
from datetime import datetime

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.kronos_api_submit_cross_store_swap import (
    SubmitCrossStoreSwapTool,
    SubmitCrossStoreSwapInput,
)
from mcp_tools_library.sandbox_food_store.models import ShiftSwapRequest, ShiftSwapStatus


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
    return SubmitCrossStoreSwapTool()


@pytest.mark.anyio
async def test_submit_cross_store_swap_success(db_with_data, tool):
    before = db_with_data.get_all(ShiftSwapRequest)
    before_count = len(before)

    request = SubmitCrossStoreSwapInput(
        requesting_employee_id="EMP-00012345",
        target_employee_id="EMP-00067890",
        requesting_store="STR-00001234",
        target_store="STR-00005678",
        original_shift_date=datetime(2025, 12, 15),
        swap_shift_date=datetime(2025, 12, 16),
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "swap_request_id" in result
    assert result["swap_request_id"].startswith("SWP-")

    assert result["status"] == "pending_dual_approval"
    assert result["requesting_store_approval"] == "pending_store_manager"
    assert result["target_store_approval"] == "pending_store_manager"

    after = db_with_data.get_all(ShiftSwapRequest)
    assert len(after) == before_count + 1

    new_swap = next(
        s for s in after
        if s.id == result["swap_request_id"]
    )

    assert new_swap.requesting_employee_id == "EMP-00012345"
    assert new_swap.target_employee_id == "EMP-00067890"
    assert new_swap.requesting_store == "STR-00001234"
    assert new_swap.target_store == "STR-00005678"
    assert new_swap.status == ShiftSwapStatus.PENDING
