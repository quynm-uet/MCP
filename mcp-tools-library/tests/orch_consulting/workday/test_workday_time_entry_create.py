import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_time_entry_create import (
    WorkdayTimeEntryCreateTool,
    WorkdayTimeEntryCreateInput,
)
from mcp_tools_library.orch_consulting.workday.models import Employee, TimeEntry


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
    return WorkdayTimeEntryCreateTool()


@pytest.mark.anyio
async def test_time_entry_create_success(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    assert len(employees) > 0
    emp = employees[0]

    input_data = WorkdayTimeEntryCreateInput(
        employee_id=emp.employee_id,
        date="2025-11-22",
        hours=8.0,
        project_code="PRJ-2025-001",
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert "entry_id" in result

    entries = db_with_data.get_all(TimeEntry)
    assert any(e.entry_id == result["entry_id"] for e in entries)


@pytest.mark.anyio
async def test_time_entry_create_employee_not_found(db_with_data, tool):
    input_data = WorkdayTimeEntryCreateInput(
        employee_id="EMP-NOT-REAL",
        date="2025-11-22",
        hours=8,
        project_code="PRJ-2025-001",
    )

    with pytest.raises(tool.ExecutionError, match="Employee 'EMP-NOT-REAL' not found"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_time_entry_create_invalid_hours(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayTimeEntryCreateInput(
        employee_id=emp.employee_id,
        date="2025-11-22",
        hours=-3.0,
        project_code="PRJ-2025-001",
    )

    with pytest.raises(tool.ExecutionError, match="Hours must be positive"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_time_entry_create_zero_hours(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayTimeEntryCreateInput(
        employee_id=emp.employee_id,
        date="2025-11-22",
        hours=0,
        project_code="PRJ-2025-001",
    )

    with pytest.raises(tool.ExecutionError, match="Hours must be positive"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_time_entry_create_empty_project_code(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayTimeEntryCreateInput(
        employee_id=emp.employee_id,
        date="2025-11-22",
        hours=8.0,
        project_code="",
    )

    with pytest.raises(tool.ExecutionError, match="Project code cannot be empty"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_time_entry_id_generation_no_duplicate(db_with_data, tool):
    first = await tool.run_with_validation(db_with_data, {
        "employee_id": "EMP-00001",
        "date": "2025-01-01",
        "hours": 8,
        "project_code": "PRJ-2025-001",
    })
    
    second = await tool.run_with_validation(db_with_data, {
        "employee_id": "EMP-00001",
        "date": "2025-01-02",
        "hours": 8,
        "project_code": "PRJ-2025-001",
    })

    assert first["entry_id"] != second["entry_id"]
    assert second["entry_id"] > first["entry_id"]
