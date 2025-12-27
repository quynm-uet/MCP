import pytest
import pathlib

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import UpdateAssetStatusTool
from mcp_tools_library.sandbox_food_store.models import Asset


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
    """Create an instance of UpdateAssetStatusTool."""
    return UpdateAssetStatusTool()


@pytest.mark.anyio
async def test_update_asset_status_to_out_of_service(db_with_data, tool):
    """Test updating asset status to Out of Service."""
    result = await tool.run_with_validation(
        db_with_data,
        {
            "asset_id": "AST-00012345",
            "status": "Out of Service",
            "notes": "Compressor failure - awaiting replacement",
        },
    )

    assert result["success"] is True
    
    # Verify the status was updated in the database
    asset = db_with_data.get_by_id(Asset, "AST-00012345")
    assert asset.status.value == "Out of Service"


@pytest.mark.anyio
async def test_update_asset_status_to_retired(db_with_data, tool):
    """Test updating asset status to Retired."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012346", "status": "Retired"}
    )

    assert result["success"] is True
    
    # Verify the status was updated in the database
    asset = db_with_data.get_by_id(Asset, "AST-00012346")
    assert asset.status.value == "Retired"


@pytest.mark.anyio
async def test_update_asset_status_to_active(db_with_data, tool):
    """Test updating asset status to Active."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012348", "status": "Active"}
    )

    assert result["success"] is True
    
    # Verify the status was updated in the database
    asset = db_with_data.get_by_id(Asset, "AST-00012348")
    assert asset.status.value == "Active"


@pytest.mark.anyio
async def test_update_asset_status_asset_not_found(db_with_data, tool):
    """Test error when asset is not found."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data, {"asset_id": "AST-99999999", "status": "Out of Service"}
        )
    
    assert "Asset not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_update_asset_status_invalid_status(db_with_data, tool):
    """Test error when invalid status value is provided."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data, {"asset_id": "AST-00012345", "status": "InvalidStatus"}
        )
    
    # Pydantic validation error for enum
    assert "Input should be" in str(exc_info.value)


@pytest.mark.anyio
async def test_update_asset_status_without_notes(db_with_data, tool):
    """Test updating status without notes parameter."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012345", "status": "Out of Service"}
    )

    assert result["success"] is True
    
    # Verify the status was updated
    asset = db_with_data.get_by_id(Asset, "AST-00012345")
    assert asset.status.value == "Out of Service"
