import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.ncr_api_get_software_update_status import (
    GetSoftwareUpdateStatusTool,
    GetSoftwareUpdateStatusInput,
)
from mcp_tools_library.sandbox_food_store.models import POSSoftwareUpdate


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[2]
    data_dir = (
        base_dir / "src" / "mcp_tools_library" / "sandbox_food_store" / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        },
    )


@pytest.fixture
def tool():
    return GetSoftwareUpdateStatusTool()


@pytest.mark.anyio
async def test_get_updates_success(db_with_data, tool):
    request = GetSoftwareUpdateStatusInput(
        store_number="STR-00001234"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["pending_updates"]) > 0


@pytest.mark.anyio
async def test_get_updates_only_pending(db_with_data, tool):
    updates = db_with_data.get_all(POSSoftwareUpdate)
    assert all(
        u.status == "pending"
        for u in updates
        if u.store_number == "STR-00001234"
    )


@pytest.mark.anyio
async def test_get_updates_store_not_found(db_with_data, tool):
    request = GetSoftwareUpdateStatusInput(
        store_number="STR-NOT-EXIST"
    )

    with pytest.raises(tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request)
