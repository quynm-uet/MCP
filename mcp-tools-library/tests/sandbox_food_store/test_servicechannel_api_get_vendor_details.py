import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.servicechannel_api_get_vendor_details import (
    GetVendorDetailsTool,
    GetVendorDetailsInput,
)
from mcp_tools_library.sandbox_food_store.models import Vendor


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
    return GetVendorDetailsTool()


@pytest.mark.anyio
async def test_get_vendor_details_success(db_with_data, tool):
    """Successfully retrieves vendor details by vendor ID."""

    vendor = db_with_data.get_all(Vendor)[0]

    request = GetVendorDetailsInput(
        vendor_id=vendor.id,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "vendor_data" in result
    assert result["vendor_data"]["id"] == vendor.id
    assert result["vendor_data"]["name"] == vendor.name
    assert result["vendor_data"]["service_type"] == vendor.service_type
    assert result["vendor_data"]["region"] == vendor.region


@pytest.mark.anyio
async def test_get_vendor_details_not_found(db_with_data, tool):
    """Fails when vendor does not exist."""

    request = GetVendorDetailsInput(
        vendor_id="VND-99999999",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
