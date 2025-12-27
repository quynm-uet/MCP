import pytest
import pathlib

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import GetStoreAssetsTool


@pytest.fixture
def db_with_data():
    """Create a database with test data."""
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
    """Create an instance of GetStoreAssetsTool."""
    return GetStoreAssetsTool()


@pytest.mark.anyio
async def test_get_store_assets_all(db_with_data, tool):
    """Test getting all assets for a store."""
    result = await tool.run_with_validation(
        db_with_data, {"store_number": "STR-00001234"}
    )

    assert len(result["assets"]) == 4
    # Check that assets have required fields from spec
    for asset in result["assets"]:
        assert "id" in asset
        assert "name" in asset
        assert "equipment_type" in asset


@pytest.mark.anyio
async def test_get_store_assets_filtered_by_type(db_with_data, tool):
    """Test getting assets filtered by equipment type."""
    result = await tool.run_with_validation(
        db_with_data,
        {"store_number": "STR-00001234", "equipment_type": "espresso_machine"},
    )

    assert len(result["assets"]) == 1
    assert result["assets"][0]["equipment_type"] == "espresso_machine"
    assert result["assets"][0]["id"] == "AST-00012345"


@pytest.mark.anyio
async def test_get_store_assets_no_matching_type(db_with_data, tool):
    """Test filtering by equipment type with no matches."""
    result = await tool.run_with_validation(
        db_with_data, {"store_number": "STR-00001234", "equipment_type": "router"}
    )

    assert len(result["assets"]) == 0


@pytest.mark.anyio
async def test_get_store_assets_store_not_found(db_with_data, tool):
    """Test error when store has no assets."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data, {"store_number": "STR-00099999"}
        )
    
    assert "Store not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_store_assets_single_asset_store(db_with_data, tool):
    """Test store with single asset."""
    result = await tool.run_with_validation(
        db_with_data, {"store_number": "STR-00005555"}
    )

    assert len(result["assets"]) == 1
    assert result["assets"][0]["id"] == "AST-00055555"
    assert result["assets"][0]["equipment_type"] == "espresso_machine"
