import pytest
import pathlib

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import CheckWarrantyStatusTool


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
    """Create an instance of CheckWarrantyStatusTool."""
    return CheckWarrantyStatusTool()


@pytest.mark.anyio
async def test_check_warranty_status_extended_warranty(db_with_data, tool):
    """Test warranty check for asset with extended warranty."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012345"}
    )

    # AST-00012345 has extended_warranty = true
    assert result["in_warranty"] is True
    assert result["warranty_status"] == "extended_warranty"
    assert result["extended_warranty"] is True
    assert result["warranty_expiration"] is not None


@pytest.mark.anyio
async def test_check_warranty_status_in_warranty(db_with_data, tool):
    """Test warranty check for asset with active standard warranty."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00055555"}
    )

    # AST-00055555 has warranty_expiration in 2026 and extended_warranty = true
    assert result["in_warranty"] is True
    assert result["extended_warranty"] is True


@pytest.mark.anyio
async def test_check_warranty_status_out_of_warranty(db_with_data, tool):
    """Test warranty check for asset with expired warranty."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012346"}
    )

    # AST-00012346 has warranty_expiration in 2023 and extended_warranty = false
    assert result["in_warranty"] is False
    assert result["warranty_status"] == "out_of_warranty"
    assert result["extended_warranty"] is False
    assert result["warranty_expiration"] is not None


@pytest.mark.anyio
async def test_check_warranty_status_no_expiration(db_with_data, tool):
    """Test warranty check for asset without warranty expiration date."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00099999"}
    )

    # AST-00099999 has warranty_expiration in 2018 and extended_warranty = false
    assert result["in_warranty"] is False
    assert result["extended_warranty"] is False


@pytest.mark.anyio
async def test_check_warranty_status_asset_not_found(db_with_data, tool):
    """Test error when asset is not found."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(db_with_data, {"asset_id": "AST-99999999"})
    
    assert "Asset not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_check_warranty_status_complete_response(db_with_data, tool):
    """Test that response contains all required fields."""
    result = await tool.run_with_validation(
        db_with_data, {"asset_id": "AST-00012345"}
    )

    # Check all required fields are present
    assert "in_warranty" in result
    assert "warranty_status" in result
    assert "warranty_expiration" in result
    assert "extended_warranty" in result
    
    # Check types
    assert isinstance(result["in_warranty"], bool)
    assert isinstance(result["warranty_status"], str)
    assert isinstance(result["extended_warranty"], bool)
