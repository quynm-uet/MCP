import os
import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import VendorServiceType, WorkOrderPriority
from mcp_tools_library.sandbox_food_store.tools.vendor_dispatch_api_get_recommended_vendor import (
    GetRecommendedVendorTool,
)


@pytest.fixture
def db_with_data():
    """Load database from initial_data files."""
    data_dir = os.path.join(
        os.path.dirname(__file__),
        "../../src/mcp_tools_library/sandbox_food_store/initial_data",
    )
    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (data_dir, "mcp_tools_library.sandbox_food_store.models")
        },
    )


@pytest.mark.anyio
async def test_get_recommended_vendor_success(db_with_data):
    tool = GetRecommendedVendorTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "store_number": "STR-00001234",
            "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
            "priority": WorkOrderPriority.URGENT.value,
        },
    )

    assert "recommended_vendor" in result
    assert "eta_hours" in result
    assert isinstance(result["recommended_vendor"], dict)
    assert isinstance(result["eta_hours"], int)

    vendor = result["recommended_vendor"]
    assert set(vendor.keys()) == {
        "id",
        "name",
        "service_type",
        "contact_phone",
        "emergency_phone",
        "sla_response_hours",
    }


@pytest.mark.anyio
async def test_get_recommended_vendor_not_found_store(db_with_data):
    tool = GetRecommendedVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00000000",
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
                "priority": WorkOrderPriority.URGENT.value,
            },
        )


@pytest.mark.anyio
async def test_get_recommended_vendor_no_vendor_in_region(db_with_data):
    tool = GetRecommendedVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00007777",
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
                "priority": WorkOrderPriority.URGENT.value,
            },
        )


@pytest.mark.anyio
async def test_get_recommended_vendor_missing_required_field(db_with_data):
    tool = GetRecommendedVendorTool()

    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_data,
            {
                "store_number": "STR-00001234",
                "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
            },
        )


@pytest.mark.anyio
async def test_get_recommended_vendor_output_field_types(db_with_data):
    tool = GetRecommendedVendorTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "store_number": "STR-00001234",
            "service_type": VendorServiceType.ESPRESSO_SERVICE.value,
            "priority": WorkOrderPriority.STANDARD.value,
        },
    )

    assert isinstance(result["eta_hours"], int)
    assert isinstance(result["recommended_vendor"]["sla_response_hours"], int)
