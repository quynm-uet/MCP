import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_pto_requests_query import (
    WorkdayPTORequestsQueryTool,
    WorkdayPTORequestsQueryInput,
)
from mcp_tools_library.orch_consulting.workday.models import PtoRequest, PTOStatus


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
    return WorkdayPTORequestsQueryTool()


@pytest.mark.anyio
async def test_pto_requests_query_all(db_with_data, tool):
    requests = db_with_data.get_all(PtoRequest)
    assert len(requests) > 0

    input_data = WorkdayPTORequestsQueryInput()
    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert "requests" in result
    assert len(result["requests"]) == len(requests)


@pytest.mark.anyio
async def test_pto_requests_query_status_pending(db_with_data, tool):
    reqs = db_with_data.get_all(PtoRequest)
    assert len(reqs) > 0

    reqs[0].pto_status = PTOStatus.PENDING
    db_with_data.update(reqs[0])

    input_data = WorkdayPTORequestsQueryInput(
        filter={
            "status": PTOStatus.PENDING.value
        }
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert all(r["pto_status"] == PTOStatus.PENDING.value for r in result["requests"])


@pytest.mark.anyio
async def test_pto_requests_query_employee(db_with_data, tool):
    reqs = db_with_data.get_all(PtoRequest)
    target = reqs[0]

    input_data = WorkdayPTORequestsQueryInput(
        filter={"employee_id": target.employee_id}
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert len(result["requests"]) >= 1
    assert all(r["employee_id"] == target.employee_id for r in result["requests"])


@pytest.mark.anyio
async def test_pto_requests_query_date_range_ignored(db_with_data, tool):
    total = len(db_with_data.get_all(PtoRequest))

    input_data = WorkdayPTORequestsQueryInput(
        filter={
            "date_range": {
                "start": "2025-01-01",
                "end": "2025-12-31"
            }
        }
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert len(result["requests"]) == total


@pytest.mark.anyio
async def test_pto_requests_query_limit(db_with_data, tool):
    input_data = WorkdayPTORequestsQueryInput(limit=1)

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert len(result["requests"]) == 1


@pytest.mark.anyio
async def test_pto_requests_query_empty_result(db_with_data, tool):
    input_data = WorkdayPTORequestsQueryInput(
        filter={"employee_id": "EMP-DOES-NOT-EXIST"}
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert len(result["requests"]) == 0


@pytest.mark.anyio
async def test_pto_requests_query_status_none(db_with_data, tool):
    """
    If status=None is passed explicitly, the tool must NOT filter by status.
    It should behave exactly as if no status filter was provided.
    """
    all_reqs = db_with_data.get_all(PtoRequest)
    total = len(all_reqs)

    input_data = WorkdayPTORequestsQueryInput(
        filter={"status": None}
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert "requests" in result
    assert len(result["requests"]) == total
