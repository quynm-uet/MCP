import pathlib
import pytest
from datetime import datetime

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.kronos_api_get_employee_schedule import (
    GetEmployeeScheduleTool,
    GetEmployeeScheduleInput,
)
from mcp_tools_library.sandbox_food_store.models import ShiftSchedule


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
    return GetEmployeeScheduleTool()


@pytest.mark.anyio
async def test_get_employee_schedule_success(db_with_data, tool):
    request = GetEmployeeScheduleInput(
        employee_id="EMP-00012345",
        start_date=datetime(2025, 12, 1),
        end_date=datetime(2025, 12, 7),
    )

    result = await tool.run_with_validation(db_with_data, request)

    shifts = result["shifts"]

    assert isinstance(shifts, list)
    assert len(shifts) >= 1

    for shift in shifts:
        assert shift["employee_id"] == "EMP-00012345"
        assert request.start_date <= datetime.fromisoformat(shift["shift_date"]) <= request.end_date


@pytest.mark.anyio
async def test_get_employee_schedule_not_found(db_with_data, tool):
    request = GetEmployeeScheduleInput(
        employee_id="EMP-NOT-EXIST",
        start_date=datetime(2025, 12, 1),
        end_date=datetime(2025, 12, 7),
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_get_employee_schedule_invalid_range(db_with_data, tool):
    request = GetEmployeeScheduleInput(
        employee_id="EMP-00012345",
        start_date=datetime(2025, 12, 10),
        end_date=datetime(2025, 12, 1),
    )

    with pytest.raises(tool.ExecutionError, match="Invalid date range"):
        await tool.run_with_validation(db_with_data, request)
