import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_training_enroll import (
    WorkdayTrainingEnrollTool,
    WorkdayTrainingEnrollInput,
)
from mcp_tools_library.orch_consulting.workday.models import Employee, TrainingEnrollment


@pytest.fixture
def db_with_data():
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
    return WorkdayTrainingEnrollTool()


@pytest.mark.anyio
async def test_training_enroll_success(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    assert len(employees) > 0

    emp = employees[0]

    input_data = WorkdayTrainingEnrollInput(
        employee_id=emp.employee_id,
        course_id="COURSE-2025-001",
        scheduled_date="2025-12-15",
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert "enrollment_id" in result
    assert isinstance(result["enrollment_id"], str)

    all_enrollments = db_with_data.get_all(TrainingEnrollment)
    created = [e for e in all_enrollments if e.enrollment_id == result["enrollment_id"]]

    assert len(created) == 1
    assert created[0].employee_id == emp.employee_id
    assert created[0].course_id == "COURSE-2025-001"
    assert created[0].scheduled_date == "2025-12-15"


@pytest.mark.anyio
async def test_training_enroll_employee_not_found(db_with_data, tool):
    input_data = WorkdayTrainingEnrollInput(
        employee_id="EMP-NOT-REAL",
        course_id="COURSE-2025-001",
        scheduled_date="2025-12-15",
    )

    with pytest.raises(tool.ExecutionError, match="Employee 'EMP-NOT-REAL' not found"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_training_enroll_empty_course_id(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    emp = employees[0]

    input_data = WorkdayTrainingEnrollInput(
        employee_id=emp.employee_id,
        course_id="",
        scheduled_date="2025-12-15",
    )

    with pytest.raises(tool.ExecutionError, match="course_id cannot be empty"):
        await tool.run_with_validation(db_with_data, input_data)
