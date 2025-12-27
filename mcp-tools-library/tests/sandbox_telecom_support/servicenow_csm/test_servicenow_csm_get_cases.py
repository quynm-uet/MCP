import pathlib
from mcp_core.db.database import InMemoryDatabase
import pytest

from mcp_tools_library.sandbox_telecom_support.servicenow_csm.tools.get_cases import (
    GetCasesTool,
    GetCasesInput,
)
from mcp_tools_library.sandbox_telecom_support.servicenow_csm.models import CaseState


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[3]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_telecom_support"
        / "servicenow_csm"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "servicenow_csm": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.servicenow_csm.models",
            )
        },
    )


@pytest.fixture
def tool():
    return GetCasesTool()


@pytest.mark.anyio
async def test_get_cases_single_by_number(db_with_data, tool):
    request = GetCasesInput(
        number="CS0000001",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["cases"]) == 1
    assert result["cases"][0]["number"] == "CS0000001"


@pytest.mark.anyio
async def test_get_cases_filter_by_state(db_with_data, tool):
    request = GetCasesInput(
        state=[CaseState.NEW],
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["cases"]) > 0
    assert all(c["state"] == CaseState.NEW for c in result["cases"])


@pytest.mark.anyio
async def test_get_cases_exclude_closed(db_with_data, tool):
    request = GetCasesInput(
        exclude_state=[CaseState.CLOSED],
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert all(c["state"] != CaseState.CLOSED for c in result["cases"])


@pytest.mark.anyio
async def test_get_cases_limit(db_with_data, tool):
    request = GetCasesInput(
        limit=1,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["cases"]) == 1


@pytest.mark.anyio
async def test_get_cases_no_results(db_with_data, tool):
    request = GetCasesInput(
        consumer="non-existent-consumer",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["cases"] == []
