"""Tests for get_available_plans tool."""

from decimal import Decimal
import pathlib

import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.tools.account_get_available_plans import GetAvailablePlansTool


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[3]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_telecom_support"
        / "main"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "account": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    """Create an instance of GetAvailablePlansTool."""
    return GetAvailablePlansTool()


@pytest.mark.anyio
async def test_get_all_active_plans(db_with_data, tool):
    """Test retrieving all active plans."""
    request_data = {"is_active": True}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "plans" in result
    assert len(result["plans"]) >= 1
    # Verify all returned plans have required fields (is_active is a filter parameter, not an output field)
    assert all("id" in p and "plan_name" in p for p in result["plans"])


@pytest.mark.anyio
async def test_get_plans_by_service_type(db_with_data, tool):
    """Test retrieving plans filtered by service type."""
    request_data = {"service_type": "Mobile Service"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["plans"]) >= 3
    assert all(p["service_type"] == "Mobile Service" for p in result["plans"])


@pytest.mark.anyio
async def test_get_plans_by_mobile_plan_type(db_with_data, tool):
    """Test retrieving plans filtered by mobile plan type."""
    request_data = {"mobile_plan_type": "Individual Plan"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["plans"]) >= 2


@pytest.mark.anyio
async def test_get_home_internet_plans(db_with_data, tool):
    """Test retrieving home internet plans."""
    request_data = {"service_type": "Home Internet", "is_active": True}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["plans"]) >= 1
    assert all(p["service_type"] == "Home Internet" for p in result["plans"])
    assert all(p["home_internet_speed_tier"] is not None for p in result["plans"])


@pytest.mark.anyio
async def test_plans_sorted_by_price(db_with_data, tool):
    """Test that plans are sorted by price ascending."""
    request_data = {"is_active": True}

    result = await tool.run_with_validation(db_with_data, request_data)

    prices = [Decimal(p["monthly_price"]) for p in result["plans"]]
    assert prices == sorted(prices)


@pytest.mark.anyio
async def test_get_plans_no_filters(db_with_data, tool):
    """Test retrieving all plans without filters."""
    request_data = {}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["plans"]) >= 5


@pytest.mark.anyio
async def test_get_unlimited_data_plans(db_with_data, tool):
    """Test retrieving plans with unlimited data."""
    request_data = {"is_active": True}

    result = await tool.run_with_validation(db_with_data, request_data)

    unlimited_plans = [p for p in result["plans"] if p["is_unlimited_data"]]
    assert len(unlimited_plans) >= 2


@pytest.mark.anyio
async def test_plans_include_all_fields(db_with_data, tool):
    """Test that plans include all required fields."""
    request_data = {"is_active": True}

    result = await tool.run_with_validation(db_with_data, request_data)

    plan = result["plans"][0]
    assert plan["id"] is not None
    assert plan["plan_name"] is not None
    assert plan["service_type"] is not None
    assert plan["monthly_price"] is not None
