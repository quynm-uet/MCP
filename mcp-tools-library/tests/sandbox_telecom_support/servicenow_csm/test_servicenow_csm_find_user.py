import pathlib
from mcp_core.db.database import InMemoryDatabase
import pytest

from mcp_tools_library.sandbox_telecom_support.servicenow_csm.tools.find_user import (
    FindUserTool,
    FindUserInput,
)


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
    return FindUserTool()


@pytest.mark.anyio
async def test_find_user_by_sys_id(db_with_data, tool):
    request = FindUserInput(
        sys_id="55555555555555555555555555555555",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["users"]) == 1
    assert result["users"][0]["kind"] == "consumer"


@pytest.mark.anyio
async def test_find_user_by_email(db_with_data, tool):
    request = FindUserInput(
        email="alice.johnson@example.com",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["users"]) >= 1
    assert all(u["email"].lower() == "alice.johnson@example.com" for u in result["users"])


@pytest.mark.anyio
async def test_find_user_name_contains(db_with_data, tool):
    request = FindUserInput(
        name_contains="john",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["users"]) > 0
    assert any("john" in u["name"].lower() for u in result["users"])


@pytest.mark.anyio
async def test_find_user_role_filter_consumer(db_with_data, tool):
    request = FindUserInput(
        name_contains="john",
        role_filter="consumer",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert all(u["kind"] == "consumer" for u in result["users"])


@pytest.mark.anyio
async def test_find_user_no_results(db_with_data, tool):
    request = FindUserInput(
        email="nobody@nowhere.invalid",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["users"] == []
