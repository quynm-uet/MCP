import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.store_lookup import (
    StoreLookupTool,
    StoreLookupInput,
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


@pytest.fixture
def tool():
    return StoreLookupTool()


@pytest.mark.anyio
async def test_store_lookup_success(db_with_data, tool):
    request = StoreLookupInput(
        store_number="STR-00001234"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "store_data" in result

    store = result["store_data"]
    assert isinstance(store, dict)

    assert store["account_number"] == "STR-00001234"
    assert store["store_tier"] is not None
    assert store["region"] is not None
    assert store["ownership_model"] is not None


@pytest.mark.anyio
async def test_store_lookup_not_found(db_with_data, tool):
    request = StoreLookupInput(
        store_number="STR-99999999"
    )

    with pytest.raises(Exception) as exc:
        await tool.run_with_validation(db_with_data, request)

    assert "not found" in str(exc.value).lower()
