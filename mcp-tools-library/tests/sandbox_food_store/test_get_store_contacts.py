import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.get_store_contacts import (
    GetStoreContactsTool,
    GetStoreContactsInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[2]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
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


@pytest.mark.anyio
async def test_get_store_contacts_success(db_with_data):
    tool = GetStoreContactsTool()

    result = await tool.run_with_validation(
        db_with_data,
        GetStoreContactsInput(store_number="STR-00001234"),
    )

    assert result["store_manager"] is not None
    assert result["district_manager"] is not None
