import pytest
import pathlib

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import GetAssetServiceHistoryTool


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
    """Create an instance of GetAssetServiceHistoryTool."""
    return GetAssetServiceHistoryTool()


@pytest.mark.anyio
async def test_get_asset_service_history_multiple_records(db_with_data, tool):
    """Test getting service history for asset with multiple work orders."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012346"}
    )

    # Asset AST-00012346 has 2 work orders
    assert len(result["service_history"]) == 2
    
    # Check that results are sorted by created_date descending (most recent first)
    assert result["service_history"][0]["id"] == "WO-00012346"  # Created 2024-10-04
    assert result["service_history"][1]["id"] == "WO-00012349"  # Created 2024-08-19


@pytest.mark.anyio
async def test_get_asset_service_history_single_record(db_with_data, tool):
    """Test getting service history for asset with single work order."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012345"}
    )

    assert len(result["service_history"]) == 1
    assert result["service_history"][0]["id"] == "WO-00012345"
    assert result["service_history"][0]["work_type"] == "repair"


@pytest.mark.anyio
async def test_get_asset_service_history_no_records(db_with_data, tool):
    """Test getting service history for asset with no work orders."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00055555"}
    )

    # Asset AST-00055555 has no work orders
    assert len(result["service_history"]) == 0


@pytest.mark.anyio
async def test_get_asset_service_history_asset_not_found(db_with_data, tool):
    """Test error when asset is not found."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(db_with_data, {"asset_id": "AST-99999999"})
    
    assert "Asset not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_asset_service_history_complete_records(db_with_data, tool):
    """Test that work order records contain all fields from spec."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012345"}
    )

    work_order = result["service_history"][0]
    
    # Check that all fields from spec are present
    assert "id" in work_order
    assert "work_type" in work_order
    assert "status" in work_order
    assert "completed_date" in work_order
    assert "actual_cost" in work_order
