import pathlib
import pytest

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.kronos_api_get_shift_swap_requests import (
    GetShiftSwapRequestsTool,
    GetShiftSwapRequestsInput,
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
    return GetShiftSwapRequestsTool()


@pytest.mark.anyio
async def test_get_shift_swap_requests_success(db_with_data, tool):
    request = GetShiftSwapRequestsInput(
        store_number="STR-00001234"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "swap_requests" in result
    assert isinstance(result["swap_requests"], list)
    assert len(result["swap_requests"]) > 0

    for swap in result["swap_requests"]:
        assert isinstance(swap, dict)

        assert "id" in swap
        assert swap["id"].startswith("SWP-")

        assert "requesting_employee_id" in swap
        assert "target_employee_id" in swap

        assert (
            swap["requesting_store"] == "STR-00001234"
            or swap["target_store"] == "STR-00001234"
        )

        assert swap["status"] == "pending"


@pytest.mark.anyio
async def test_get_shift_swap_requests_not_found(db_with_data, tool):
    request = GetShiftSwapRequestsInput(
        store_number="STR-99999999"
    )

    with pytest.raises(Tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request)
