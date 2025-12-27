import pytest
import pathlib

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import GetAssetDetailsTool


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
    """Create an instance of GetAssetDetailsTool."""
    return GetAssetDetailsTool()


@pytest.mark.anyio
async def test_get_asset_details_by_id(db_with_data, tool):
    """Test getting asset details by ID."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012345"}
    )

    assert result["asset_data"]["id"] == "AST-00012345"
    assert result["asset_data"]["name"] == "Mastrena Espresso Machine - Main Bar"
    assert result["asset_data"]["equipment_type"] == "espresso_machine"
    assert result["asset_data"]["store_number"] == "STR-00001234"
    assert result["asset_data"]["criticality"] == "critical"


@pytest.mark.anyio
async def test_get_asset_details_by_asset_tag(db_with_data, tool):
    """Test getting asset details by asset tag."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012346"}
    )

    assert result["asset_data"]["id"] == "AST-00012346"
    assert result["asset_data"]["asset_tag"] == "AST-00012346"
    assert result["asset_data"]["name"] == "Walk-in Refrigerator"


@pytest.mark.anyio
async def test_get_asset_details_not_found(db_with_data, tool):
    """Test error when asset is not found."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(db_with_data, {"asset_id": "AST-99999999"})
    
    assert "Asset not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_asset_details_complete_record(db_with_data, tool):
    """Test that all fields are returned in asset details."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012345"}
    )

    asset_data = result["asset_data"]
    
    # Check all required fields exist
    assert "id" in asset_data
    assert "name" in asset_data
    assert "serial_number" in asset_data
    assert "asset_tag" in asset_data
    assert "status" in asset_data
    assert "account_id" in asset_data
    assert "store_number" in asset_data
    assert "equipment_type" in asset_data
    assert "equipment_category" in asset_data
    assert "manufacturer" in asset_data
    assert "model_number" in asset_data
    assert "install_date" in asset_data
    assert "purchase_date" in asset_data
    assert "warranty_expiration" in asset_data
    assert "extended_warranty" in asset_data
    assert "last_service_date" in asset_data
    assert "service_vendor_id" in asset_data
    assert "criticality" in asset_data
    assert "age_months" in asset_data
    assert "total_service_calls" in asset_data
