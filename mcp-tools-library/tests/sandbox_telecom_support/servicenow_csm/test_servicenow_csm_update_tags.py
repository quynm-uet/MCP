import pathlib
from mcp_core.db.database import InMemoryDatabase
import pytest

from mcp_tools_library.sandbox_telecom_support.servicenow_csm.tools.update_tags import (
    UpdateTagsTool,
    UpdateTagsInput,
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
    return UpdateTagsTool()


@pytest.mark.anyio
async def test_update_tags_add(db_with_data, tool):
    request = UpdateTagsInput(
        number="CS0000001",
        add="vip,urgent",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "vip" in result["tags"]
    assert "urgent" in result["tags"]


@pytest.mark.anyio
async def test_update_tags_remove(db_with_data, tool):
    request = UpdateTagsInput(
        number="CS0000001",
        remove="vip",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "vip" not in result["tags"]


@pytest.mark.anyio
async def test_update_tags_add_idempotent(db_with_data, tool):
    request = UpdateTagsInput(
        number="CS0000001",
        add="vip,vip",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["tags"].count("vip") == 1


@pytest.mark.anyio
async def test_update_tags_add_and_remove(db_with_data, tool):
    request = UpdateTagsInput(
        number="CS0000001",
        add="escalated",
        remove="urgent",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "escalated" in result["tags"]
    assert "urgent" not in result["tags"]


@pytest.mark.anyio
async def test_update_tags_case_not_found(db_with_data, tool):
    request = UpdateTagsInput(
        number="CS-NOT-EXIST",
        add="vip",
    )

    with pytest.raises(tool.ExecutionError, match="case_not_found"):
        await tool.run_with_validation(db_with_data, request)
