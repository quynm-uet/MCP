import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.orch_consulting.workday.tools.workday_staffing_query import (
    WorkdayStaffingQueryTool,
    WorkdayStaffingQueryInput,
)
from mcp_tools_library.orch_consulting.workday.models import StaffingAssignment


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
    return WorkdayStaffingQueryTool()


@pytest.mark.anyio
async def test_staffing_query_no_filters(db_with_data, tool):
    all_records = db_with_data.get_all(StaffingAssignment)

    request = WorkdayStaffingQueryInput()

    result = await tool.run_with_validation(db_with_data, request)

    assert isinstance(result, dict)
    assert len(result["staffing_records"]) == len(all_records)


@pytest.mark.anyio
async def test_staffing_query_filter_project(db_with_data, tool):
    records = db_with_data.get_all(StaffingAssignment)
    target = records[0]

    request = WorkdayStaffingQueryInput(project_code=target.project_code)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["staffing_records"]) >= 1
    for r in result["staffing_records"]:
        assert r["project_code"] == target.project_code


@pytest.mark.anyio
async def test_staffing_query_filter_employee(db_with_data, tool):
    records = db_with_data.get_all(StaffingAssignment)
    target = records[0]

    request = WorkdayStaffingQueryInput(employee_id=target.employee_id)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["staffing_records"]) >= 1
    for r in result["staffing_records"]:
        assert r["employee_id"] == target.employee_id


@pytest.mark.anyio
async def test_staffing_query_filter_status(db_with_data, tool):
    records = db_with_data.get_all(StaffingAssignment)
    target = records[0]

    request = WorkdayStaffingQueryInput(staffing_status=target.staffing_status.value)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["staffing_records"]) >= 1
    for r in result["staffing_records"]:
        assert r["staffing_status"] == target.staffing_status.value


@pytest.mark.anyio
async def test_staffing_query_filter_job_title(db_with_data, tool):
    records = db_with_data.get_all(StaffingAssignment)
    target = records[0]

    request = WorkdayStaffingQueryInput(job_title=target.job_title.value)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["staffing_records"]) >= 1
    for r in result["staffing_records"]:
        assert r["job_title"] == target.job_title.value


@pytest.mark.anyio
async def test_staffing_query_limit(db_with_data, tool):
    request = WorkdayStaffingQueryInput(limit=1)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["staffing_records"]) == 1


@pytest.mark.anyio
async def test_staffing_query_combined_filters(db_with_data, tool):
    records = db_with_data.get_all(StaffingAssignment)
    target = records[0]

    request = WorkdayStaffingQueryInput(
        project_code=target.project_code,
        employee_id=target.employee_id,
        staffing_status=target.staffing_status.value,
        job_title=target.job_title.value,
        limit=5,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["staffing_records"]) >= 1

    for r in result["staffing_records"]:
        assert r["project_code"] == target.project_code
        assert r["employee_id"] == target.employee_id
        assert r["staffing_status"] == target.staffing_status.value
        assert r["job_title"] == target.job_title.value


@pytest.mark.anyio
async def test_staffing_query_no_results(db_with_data, tool):
    request = WorkdayStaffingQueryInput(project_code="PRJ-NOT-FOUND")

    result = await tool.run_with_validation(db_with_data, request)

    assert result["staffing_records"] == []
