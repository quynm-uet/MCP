import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_pto_request_create import (
    WorkdayPTORequestCreateTool,
    WorkdayPTORequestCreateInput,
)
from mcp_tools_library.orch_consulting.workday.models import (
    Employee,
    PtoRequest,
    LeaveType,
)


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
    return WorkdayPTORequestCreateTool()


@pytest.mark.anyio
async def test_pto_request_create_success(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    assert len(employees) > 0
    emp = employees[0]

    input_data = WorkdayPTORequestCreateInput(
        employee_id=emp.employee_id,
        leave_type=LeaveType.PTO,
        start_date="2025-12-20",
        end_date="2025-12-27",
        hours=40.0,
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert "request_id" in result

    requests = db_with_data.get_all(PtoRequest)
    assert any(r.pto_request_id == result["request_id"] for r in requests)


@pytest.mark.anyio
async def test_pto_request_create_employee_not_found(db_with_data, tool):
    input_data = WorkdayPTORequestCreateInput(
        employee_id="EMP-NO-SUCH",
        leave_type=LeaveType.PTO,
        start_date="2025-12-20",
        end_date="2025-12-27",
        hours=8.0,
    )

    with pytest.raises(tool.ExecutionError, match="Employee 'EMP-NO-SUCH' not found"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_pto_request_create_invalid_date_range(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayPTORequestCreateInput(
        employee_id=emp.employee_id,
        leave_type=LeaveType.PTO,
        start_date="2025-12-27",
        end_date="2025-12-20",
        hours=8.0,
    )

    with pytest.raises(tool.ExecutionError, match="End date cannot be earlier than start date"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_pto_request_create_invalid_hours(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayPTORequestCreateInput(
        employee_id=emp.employee_id,
        leave_type=LeaveType.PTO,
        start_date="2025-12-20",
        end_date="2025-12-27",
        hours=-5.0,
    )

    with pytest.raises(tool.ExecutionError, match="Hours must be positive"):
        await tool.run_with_validation(db_with_data, input_data)
