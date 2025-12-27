"""Tests for payment_add_payment_method tool."""

import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import PaymentMethod, BillingAccount
from mcp_tools_library.sandbox_telecom_support.main.tools.payment_add_payment_method import AddPaymentMethodTool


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
            "payment": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    return AddPaymentMethodTool()


@pytest.mark.anyio
async def test_add_payment_method_success(db_with_data, tool):
    """Test successfully adding a new payment method."""
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "payment_method_type": "Bank Account (ACH)",
            "last_four_digits": "5678",
            "billing_name": "John Doe",
            "is_primary": False
        }
    )

    assert "payment_method_id" in result
    payment_method_id = result["payment_method_id"]
    assert payment_method_id.startswith("PAYM-")

    # Verify the payment method was created
    created_pm = db_with_data.get_by_id(PaymentMethod, payment_method_id)
    assert created_pm is not None
    assert created_pm.billing_account_id == "BILL-12345678"
    assert created_pm.payment_method_type.value == "Bank Account (ACH)"
    assert created_pm.last_four_digits == "5678"
    assert created_pm.is_active is True
    assert created_pm.is_primary is False


@pytest.mark.anyio
async def test_add_payment_method_as_primary(db_with_data, tool):
    """Test adding a payment method as primary updates other methods."""
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "payment_method_type": "Debit Card",
            "last_four_digits": "9876",
            "expiration_month": 6,
            "expiration_year": 2028,
            "billing_name": "John Doe",
            "is_primary": True
        }
    )

    assert "payment_method_id" in result
    payment_method_id = result["payment_method_id"]

    # Verify the new payment method is primary
    new_pm = db_with_data.get_by_id(PaymentMethod, payment_method_id)
    assert new_pm.is_primary is True

    # Verify the old primary payment method is now not primary
    old_pm = db_with_data.get_by_id(PaymentMethod, "PAYM-12345678")
    assert old_pm.is_primary is False

    # Verify billing account's primary_payment_method_id was updated
    billing_account = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    assert billing_account.primary_payment_method_id == payment_method_id


@pytest.mark.anyio
async def test_add_payment_method_with_expiration(db_with_data, tool):
    """Test adding a payment method with expiration date."""
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-11111111",
            "payment_method_type": "Credit Card",
            "last_four_digits": "1111",
            "expiration_month": 12,
            "expiration_year": 2029,
            "billing_name": "Robert Johnson",
            "is_primary": False
        }
    )

    assert "payment_method_id" in result
    payment_method_id = result["payment_method_id"]

    # Verify the payment method was created with expiration
    created_pm = db_with_data.get_by_id(PaymentMethod, payment_method_id)
    assert created_pm.expiration_month == 12
    assert created_pm.expiration_year == 2029


@pytest.mark.anyio
async def test_add_payment_method_expired_card(db_with_data, tool):
    """Test error when adding an expired card."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-12345678",
                "payment_method_type": "Credit Card",
                "last_four_digits": "1111",
                "expiration_month": 1,
                "expiration_year": 2020,
                "billing_name": "John Doe",
                "is_primary": False
            }
        )

    assert "invalid payment method data" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_add_payment_method_billing_account_not_found(db_with_data, tool):
    """Test error when billing account does not exist."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-00000000",
                "payment_method_type": "Credit Card",
                "last_four_digits": "1111",
                "billing_name": "Jane Doe"
            }
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_add_payment_method_without_expiration(db_with_data, tool):
    """Test adding a payment method without expiration (bank account)."""
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-22222222",
            "payment_method_type": "Bank Account (ACH)",
            "last_four_digits": "3456",
            "billing_name": "Emily Davis"
        }
    )

    assert "payment_method_id" in result
    payment_method_id = result["payment_method_id"]

    # Verify the payment method was created without expiration
    created_pm = db_with_data.get_by_id(PaymentMethod, payment_method_id)
    assert created_pm.expiration_month is None
    assert created_pm.expiration_year is None
