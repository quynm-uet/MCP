import pathlib
import pytest
from datetime import datetime

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.kronos_api_get_time_punches import (
    GetTimePunchesTool,
    GetTimePunchesInput,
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
    return GetTimePunchesTool()


@pytest.mark.anyio
async def test_get_time_punches_success(db_with_data, tool):
    # Using actual data from time_punches.json: TP-00000001
    # employee_id="EMP-00012345", punch_date="2025-12-05"
    request = GetTimePunchesInput(
        employee_id="EMP-00012345",
        date=datetime(2025, 12, 5),
    )

    result = await tool.run_with_validation(db_with_data, request)

    punches = result["punches"]

    assert isinstance(punches, list)
    assert len(punches) == 1
    assert punches[0]["punch_in"] == "08:00"
    assert punches[0]["hours_worked"] == 8


@pytest.mark.anyio
async def test_get_time_punches_not_found(db_with_data, tool):
    request = GetTimePunchesInput(
        employee_id="EMP-00012345",
        date=datetime(2025, 12, 25),
    )

    with pytest.raises(tool.ExecutionError, match="No time punches found"):
        await tool.run_with_validation(db_with_data, request)
