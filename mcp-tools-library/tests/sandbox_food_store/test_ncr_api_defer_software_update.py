import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.ncr_api_defer_software_update import (
    DeferSoftwareUpdateTool,
    DeferSoftwareUpdateInput,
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
    return DeferSoftwareUpdateTool()


@pytest.mark.anyio
async def test_defer_optional_update_success(db_with_data, tool):
    request = DeferSoftwareUpdateInput(
        store_number="STR-00005678",
        defer_hours=12,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["success"] is True
    assert result["new_scheduled_time"] is not None


@pytest.mark.anyio
async def test_defer_mandatory_update_fails(db_with_data, tool):
    update = next(u for u in db_with_data.get_all(POSSoftwareUpdate) if u.update_type == "mandatory")

    request = DeferSoftwareUpdateInput(
        store_number=update.store_number,
        defer_hours=12,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["success"] is False
    assert result["reason"] == "mandatory_update"


@pytest.mark.anyio
async def test_defer_no_updates(db_with_data, tool):
    request = DeferSoftwareUpdateInput(
        store_number="STR-NO-UPDATES",
        defer_hours=6,
    )

    with pytest.raises(tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request)
