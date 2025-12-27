import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.servicechannel_api_get_vendors_for_service import (
    GetVendorsForServiceTool,
    GetVendorsForServiceInput,
)
from mcp_tools_library.sandbox_food_store.models import VendorServiceType, Region, Vendor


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
    return GetVendorsForServiceTool()


@pytest.mark.anyio
async def test_get_vendors_for_service_success(db_with_data, tool):
    """Successfully retrieves vendors filtered by service type and region."""
    request = GetVendorsForServiceInput(
        service_type=VendorServiceType.ESPRESSO_SERVICE,
        region=Region.NORTH_AMERICA,
    )

    result = await tool.run_with_validation(db_with_data, request)

    vendors = result["vendors"]

    assert len(vendors) > 0
    assert all(v["service_type"] == VendorServiceType.ESPRESSO_SERVICE for v in vendors)
    assert all(v["region"] == Region.NORTH_AMERICA for v in vendors)
    assert all(v["is_active"] is True for v in vendors)

    sla_values = [v["sla_response_hours"] for v in vendors]
    assert sla_values == sorted(sla_values)


@pytest.mark.anyio
async def test_get_vendors_for_service_no_results(db_with_data, tool):
    """Fails when no active vendors match criteria."""

    request = GetVendorsForServiceInput(
        service_type=VendorServiceType.ESPRESSO_SERVICE,
        region=Region.APAC,
    )

    with pytest.raises(tool.ExecutionError, match="No active vendors found"):
        await tool.run_with_validation(db_with_data, request)
