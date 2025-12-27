import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.orch_consulting.workday.tools.workday_staffing_get import (
    WorkdayStaffingGetTool,
    WorkdayStaffingGetInput,
)
from mcp_tools_library.orch_consulting.workday.models import StaffingAssignment


@pytest.fixture
def db_with_data():
    """Load Workday initial data from orch_consulting."""
    base_dir = pathlib.Path(__file__).parents[3]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "orch_consulting"
        / "workday"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "workday": (
                str(data_dir),
                "mcp_tools_library.orch_consulting.workday.models",
            )
        }
    )


@pytest.fixture
def tool():
    return WorkdayStaffingGetTool()


@pytest.mark.anyio
async def test_staffing_get_success(db_with_data, tool):
    staffing = db_with_data.get_all(StaffingAssignment)
    assert len(staffing) > 0

    target = staffing[0]

    request = WorkdayStaffingGetInput(employee_id=target.employee_id)

    result = await tool.run_with_validation(db_with_data, request)

    assert isinstance(result, dict)
    assert "staffing" in result

    out = result["staffing"]

    assert out["employee_id"] == target.employee_id
    assert out["staffing_id"] == target.staffing_id
    assert out["staffing_status"] == target.staffing_status.value


@pytest.mark.anyio
async def test_staffing_get_not_found(db_with_data, tool):
    request = WorkdayStaffingGetInput(employee_id="EMP-NOT-A-THING")

    with pytest.raises(tool.ExecutionError, match="No staffing assignment found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_staffing_get_as_of_date_ignored(db_with_data, tool):
    staffing = db_with_data.get_all(StaffingAssignment)
    target = staffing[0]

    request = WorkdayStaffingGetInput(
        employee_id=target.employee_id,
        as_of_date="2025-11-23"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["staffing"]["employee_id"] == target.employee_id


@pytest.mark.anyio
async def test_staffing_get_first_match_consistency(db_with_data, tool):
    assignments = db_with_data.get_all(StaffingAssignment)
    assert len(assignments) > 0

    target_emp = assignments[0].employee_id

    request = WorkdayStaffingGetInput(employee_id=target_emp)

    first = await tool.run_with_validation(db_with_data, request)
    second = await tool.run_with_validation(db_with_data, request)

    assert first["staffing"]["staffing_id"] == second["staffing"]["staffing_id"]
