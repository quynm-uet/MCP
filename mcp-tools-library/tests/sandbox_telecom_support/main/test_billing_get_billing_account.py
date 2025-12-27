"""Tests for get_billing_account tool."""

import pathlib

import pytest

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.main.models import BillingAccount
from mcp_tools_library.sandbox_telecom_support.main.tools.billing_get_billing_account import GetBillingAccountTool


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
            "billing": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    """Create an instance of GetBillingAccountTool."""
    return GetBillingAccountTool()


@pytest.mark.anyio
async def test_get_billing_account_by_id(db_with_data, tool):
    """Test retrieving billing account by billing_account_id."""
    result = await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-12345678"})

    acct = result["billing_account"]
    assert acct["id"] == "BILL-12345678"
    assert acct["customer_profile_id"] == "CUST-12345678"
    assert acct["account_balance"] == "125.50"
    assert acct["current_balance"] == "125.50"
    assert acct["past_due_amount"] == "0.00"
    assert acct["billing_cycle"] == "Monthly (standard)"
    assert acct["billing_day"] == 15
    assert acct["primary_payment_method_id"] == "PAYM-11111111"


@pytest.mark.anyio
async def test_get_billing_account_by_customer_profile_id(db_with_data, tool):
    """Test retrieving billing account by customer_profile_id (first match)."""
    result = await tool.run_with_validation(db_with_data, {"customer_profile_id": "CUST-22222222"})

    acct = result["billing_account"]
    assert acct["id"] == "BILL-22222222"
    assert acct["customer_profile_id"] == "CUST-22222222"
    assert acct["account_balance"] == "375.00"
    assert acct["current_balance"] == "200.00"


@pytest.mark.anyio
async def test_get_billing_account_with_past_due(db_with_data, tool):
    """Test retrieving billing account with past due amount."""
    result = await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-22222222"})

    acct = result["billing_account"]
    assert acct["id"] == "BILL-22222222"
    assert acct["past_due_amount"] == "175.00"
    assert acct["current_balance"] == "200.00"
    assert acct["account_balance"] == "375.00"


@pytest.mark.anyio
async def test_get_billing_account_not_found_by_id(db_with_data, tool):
    """Test error when billing account not found by ID."""
    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-99999999"})
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_billing_account_not_found_by_customer_id(db_with_data, tool):
    """Test error when billing account not found by customer profile ID."""
    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, {"customer_profile_id": "CUST-99999999"})
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_billing_account_prefers_billing_id(db_with_data, tool):
    """Test that billing_account_id is preferred when both parameters are provided."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678", "customer_profile_id": "CUST-22222222"},
    )

    acct = result["billing_account"]
    assert acct["id"] == "BILL-12345678"
    assert acct["customer_profile_id"] == "CUST-12345678"


@pytest.mark.anyio
async def test_get_billing_account_requires_identifier(db_with_data, tool):
    """Tool should reject empty input (both identifiers missing)."""
    with pytest.raises(Exception):
        await tool.run_with_validation(db_with_data, {})