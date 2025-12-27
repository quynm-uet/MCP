import pathlib
import pytest
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.orch_consulting.workday.tools.workday_employees_query import (
    WorkdayEmployeesQueryTool,
    WorkdayEmployeesQueryInput,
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
    return WorkdayEmployeesQueryTool()


@pytest.mark.anyio
async def test_employees_query_no_filters(db_with_data, tool):
    """With no filters → return all employees."""
    all_emps = db_with_data.get_all(Employee)

    request = WorkdayEmployeesQueryInput()
    result = await tool.run_with_validation(db_with_data, request)

    assert isinstance(result, dict)
    assert "employees" in result
    assert len(result["employees"]) == len(all_emps)


@pytest.mark.anyio
async def test_employees_query_filter_job_title(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    target = None
    for e in employees:
        if e.job_title:
            target = e
            break

    assert target is not None, "No employee with job_title found in initial data"

    request = WorkdayEmployeesQueryInput(job_title=target.job_title)
    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["employees"]) >= 1
    for e in result["employees"]:
        assert e["job_title"] == target.job_title


@pytest.mark.anyio
async def test_employees_query_filter_department(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    target = next((e for e in employees if e.department_id), None)
    assert target is not None

    request = WorkdayEmployeesQueryInput(department_id=target.department_id)
    result = await tool.run_with_validation(db_with_data, request)

    for e in result["employees"]:
        assert e["department_id"] == target.department_id


@pytest.mark.anyio
async def test_employees_query_filter_office(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    target = next((e for e in employees if e.office), None)
    assert target is not None

    request = WorkdayEmployeesQueryInput(office_location=target.office)
    result = await tool.run_with_validation(db_with_data, request)

    for e in result["employees"]:
        assert e["office"] == target.office


@pytest.mark.anyio
async def test_employees_query_filter_status(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    target = employees[0]

    request = WorkdayEmployeesQueryInput(status=target.employment_status.value)
    result = await tool.run_with_validation(db_with_data, request)

    for e in result["employees"]:
        assert e["employment_status"] == target.employment_status.value


@pytest.mark.anyio
async def test_employees_query_limit(db_with_data, tool):
    request = WorkdayEmployeesQueryInput(limit=2)
    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["employees"]) == 2


@pytest.mark.anyio
async def test_employees_query_no_results(db_with_data, tool):
    request = WorkdayEmployeesQueryInput(job_title="NON_EXISTENT_TITLE_999")
    result = await tool.run_with_validation(db_with_data, request)

    assert result["employees"] == []


@pytest.mark.anyio
async def test_employees_query_combined_filters(db_with_data, tool):
    employees = db_with_data.get_all(Employee)
    target = employees[0]

    request = WorkdayEmployeesQueryInput(
        job_title=target.job_title,
        department_id=target.department_id,
        office_location=target.office,
        status=target.employment_status.value,
        limit=5
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["employees"]) >= 1
    for e in result["employees"]:
        if target.job_title is not None:
            assert e["job_title"] == target.job_title
        if target.department_id is not None:
            assert e["department_id"] == target.department_id
        if target.office is not None:
            assert e["office"] == target.office
        assert e["employment_status"] == target.employment_status.value
