"""Tests for add_service_line tool."""

import pathlib

import pytest
from mcp_core import Tool

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.tools.account_add_service_line import AddServiceLineTool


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
    """Create an instance of AddServiceLineTool."""
    return AddServiceLineTool()


@pytest.mark.anyio
async def test_add_home_internet_line(db_with_data, tool):
    """Test adding a home internet service line."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "customer_profile_id": "CUST-00000001",
        "service_type": "Home Internet",
        "plan_id": "PLAN-00000005",
        "service_address_line1": "123 Main St",
        "service_city": "Chicago",
        "service_state": "IL",
        "service_zip": "60601",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["line_id"] is not None
    assert result["activation_id"] is not None
    assert result["line_id"].startswith("LINE-")
    assert result["activation_id"].startswith("ACTV-")


@pytest.mark.anyio
async def test_add_mobile_line_without_address(db_with_data, tool):
    """Test adding mobile service line without address (allowed)."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "customer_profile_id": "CUST-00000001",
        "service_type": "Mobile Service",
        "plan_id": "PLAN-00000001",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["line_id"] is not None
    assert result["activation_id"] is not None


@pytest.mark.anyio
async def test_add_line_missing_required_address_for_home_internet(
    db_with_data, tool
):
    """Test adding home internet line without required address."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "customer_profile_id": "CUST-00000001",
        "service_type": "Home Internet",
        "plan_id": "PLAN-00000005",
    }

    with pytest.raises(Tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request_data)


@pytest.mark.anyio
async def test_add_line_invalid_billing_account(db_with_data, tool):
    """Test adding line with invalid billing account."""
    request_data = {
        "billing_account_id": "BILL-99999999",
        "customer_profile_id": "CUST-00000001",
        "service_type": "Home Internet",
        "plan_id": "PLAN-00000005",
        "service_address_line1": "123 Main St",
        "service_city": "Chicago",
        "service_state": "IL",
        "service_zip": "60601",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Billing account not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_add_line_invalid_customer_profile(db_with_data, tool):
    """Test adding line with invalid customer profile."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "customer_profile_id": "CUST-99999999",
        "service_type": "Home Internet",
        "plan_id": "PLAN-00000005",
        "service_address_line1": "123 Main St",
        "service_city": "Chicago",
        "service_state": "IL",
        "service_zip": "60601",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Customer profile not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_add_line_invalid_plan(db_with_data, tool):
    """Test adding line with invalid plan."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "customer_profile_id": "CUST-00000001",
        "service_type": "Home Internet",
        "plan_id": "PLAN-99999999",
        "service_address_line1": "123 Main St",
        "service_city": "Chicago",
        "service_state": "IL",
        "service_zip": "60601",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Plan not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_add_line_with_device(db_with_data, tool):
    """Test adding service line with device ID."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "customer_profile_id": "CUST-00000001",
        "service_type": "Mobile Service",
        "plan_id": "PLAN-00000001",
        "device_id": "DEV-00000001",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["line_id"] is not None
    assert result["activation_id"] is not None
