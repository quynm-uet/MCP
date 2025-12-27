import pathlib
from mcp_core.db.database import InMemoryDatabase
import pytest

from mcp_tools_library.orch_consulting.workday.tools.workday_time_entries_query import (
    WorkdayTimeEntriesQueryTool,
    WorkdayTimeEntriesQueryInput,
)
from mcp_tools_library.orch_consulting.workday.models import TimeEntry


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
    return WorkdayTimeEntriesQueryTool()


@pytest.mark.anyio
async def test_time_entries_query_filter_employee(db_with_data, tool):
    entries = db_with_data.get_all(TimeEntry)
    target = entries[0]

    request = WorkdayTimeEntriesQueryInput(employee_id=target.employee_id)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["entries"]) >= 1
    for e in result["entries"]:
        assert e["employee_id"] == target.employee_id


@pytest.mark.anyio
async def test_time_entries_query_filter_project(db_with_data, tool):
    entries = db_with_data.get_all(TimeEntry)
    target = entries[0]

    request = WorkdayTimeEntriesQueryInput(project_code=target.project_code)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["entries"]) >= 1
    for e in result["entries"]:
        assert e["project_code"] == target.project_code


@pytest.mark.anyio
async def test_time_entries_query_filter_date_range(db_with_data, tool):
    entries = db_with_data.get_all(TimeEntry)
    target = entries[0]

    dr = {"start": target.date, "end": target.date}

    request = WorkdayTimeEntriesQueryInput(date_range=dr)

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["entries"]) >= 1
    for e in result["entries"]:
        assert dr["start"] <= e["date"] <= dr["end"]


@pytest.mark.anyio
async def test_time_entries_query_combined_filters(db_with_data, tool):
    entries = db_with_data.get_all(TimeEntry)
    target = entries[0]

    request = WorkdayTimeEntriesQueryInput(
        employee_id=target.employee_id,
        project_code=target.project_code,
        date_range={"start": target.date, "end": target.date},
        limit=5,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["entries"]) >= 1
    for e in result["entries"]:
        assert e["employee_id"] == target.employee_id
        assert e["project_code"] == target.project_code
        assert target.date <= e["date"] <= target.date
