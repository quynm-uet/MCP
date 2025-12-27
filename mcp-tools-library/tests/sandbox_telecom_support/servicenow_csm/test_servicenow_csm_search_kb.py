import pathlib
from mcp_core.db.database import InMemoryDatabase
import pytest

from mcp_tools_library.sandbox_telecom_support.servicenow_csm.tools.search_kb import (
    SearchKBTool,
    SearchKBInput,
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
    return SearchKBTool()


@pytest.mark.anyio
async def test_search_kb_basic_match(db_with_data, tool):
    request = SearchKBInput(
        query="billing",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["articles"]) > 0
    assert any(
        "billing" in a["short_description"].lower()
        or "billing" in a["text"].lower()
        for a in result["articles"]
    )


@pytest.mark.anyio
async def test_search_kb_limit(db_with_data, tool):
    request = SearchKBInput(
        query="billing",
        limit=1,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["articles"]) == 1


@pytest.mark.anyio
async def test_search_kb_only_published(db_with_data, tool):
    request = SearchKBInput(
        query="internal",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert all(
        a["workflow_state"] == "published"
        for a in result["articles"]
    )


@pytest.mark.anyio
async def test_search_kb_no_results(db_with_data, tool):
    request = SearchKBInput(
        query="completely-nonexistent-term",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["articles"] == []


@pytest.mark.anyio
async def test_search_kb_empty_query_error(db_with_data, tool):
    request = SearchKBInput(
        query="",
    )

    with pytest.raises(tool.ExecutionError, match="missing_required_field"):
        await tool.run_with_validation(db_with_data, request)
