import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_employee_get import (
    WorkdayEmployeeGetTool,
    WorkdayEmployeeGetInput,
)
from mcp_tools_library.orch_consulting.workday.models import Employee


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
    return WorkdayEmployeeGetTool()


@pytest.mark.anyio
async def test_workday_employee_get_success(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    assert len(employees) > 0

    emp = employees[0]

    input_data = WorkdayEmployeeGetInput(employee_id=emp.employee_id)
    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert result["employee"]["employee_id"] == emp.employee_id
    assert result["employee"]["first_name"] == emp.first_name
    assert result["employee"]["last_name"] == emp.last_name


@pytest.mark.anyio
async def test_workday_employee_get_not_found(db_with_data, tool):
    input_data = WorkdayEmployeeGetInput(employee_id="EMP-DOES-NOT-EXIST")

    with pytest.raises(tool.ExecutionError, match="Employee 'EMP-DOES-NOT-EXIST' not found"):
        await tool.run_with_validation(db_with_data, input_data)
