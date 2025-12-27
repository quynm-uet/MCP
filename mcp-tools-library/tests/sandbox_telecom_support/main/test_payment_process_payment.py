"""Tests for payment_process_payment tool."""

import pathlib
import pytest
from decimal import Decimal

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import PaymentTransaction, BillingAccount
from mcp_tools_library.sandbox_telecom_support.main.tools.payment_process_payment import ProcessPaymentTool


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
    return ProcessPaymentTool()


@pytest.mark.anyio
async def test_process_payment_success(db_with_data, tool):
    """Test successfully processing a payment."""
    # Use BILL-87654321 which has a balance
    initial_balance = db_with_data.get_by_id(BillingAccount, "BILL-87654321").current_balance

    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-87654321",
            "payment_method_id": "PAYM-87654321",
            "amount": 50.00,
            "transaction_type": "One-time Payment"
        }
    )

    assert "transaction_id" in result
    assert "payment_status" in result
    transaction_id = result["transaction_id"]
    payment_status = result["payment_status"]

    # Verify transaction was created
    created_tx = db_with_data.get_by_id(PaymentTransaction, transaction_id)
    assert created_tx is not None
    assert created_tx.billing_account_id == "BILL-87654321"
    assert created_tx.payment_method_id == "PAYM-87654321"
    assert created_tx.amount == Decimal("50.00")

    # If payment was successful, verify account balance was updated
    if payment_status == "Paid":
        assert "updated_account_balance" in result
        billing_account = db_with_data.get_by_id(BillingAccount, "BILL-87654321")
        expected_balance = float(Decimal(str(initial_balance)) - Decimal("50.00"))
        assert abs(billing_account.current_balance - Decimal(str(expected_balance))) < Decimal("0.01")
    elif payment_status == "Failed":
        assert "failure_reason" in result
        assert result["failure_reason"] in ["Insufficient funds", "Card declined"]


@pytest.mark.anyio
async def test_process_payment_reduces_past_due(db_with_data, tool):
    """Test that payment reduces past due amount."""
    # Use BILL-87654321 which has past_due_amount = 75.50
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-87654321",
            "payment_method_id": "PAYM-87654321",
            "amount": 75.50,
            "transaction_type": "One-time Payment"
        }
    )

    # If payment succeeded, verify past due was reduced
    if result["payment_status"] == "Paid":
        billing_account = db_with_data.get_by_id(BillingAccount, "BILL-87654321")
        assert billing_account.past_due_amount == Decimal("0.00")


@pytest.mark.anyio
async def test_process_payment_invalid_amount(db_with_data, tool):
    """Test error when payment amount is invalid (negative or zero)."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-12345678",
                "payment_method_id": "PAYM-12345678",
                "amount": -50.00,
                "transaction_type": "One-time Payment"
            }
        )

    assert "invalid payment amount" in str(exc_info.value).lower()

    # Test with zero amount
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-12345678",
                "payment_method_id": "PAYM-12345678",
                "amount": 0.00,
                "transaction_type": "One-time Payment"
            }
        )

    assert "invalid payment amount" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_process_payment_billing_account_not_found(db_with_data, tool):
    """Test error when billing account does not exist."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-00000000",
                "payment_method_id": "PAYM-12345678",
                "amount": 50.00,
                "transaction_type": "One-time Payment"
            }
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_process_payment_payment_method_not_found(db_with_data, tool):
    """Test error when payment method does not exist."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-12345678",
                "payment_method_id": "PAYM-00000000",
                "amount": 50.00,
                "transaction_type": "One-time Payment"
            }
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_process_payment_inactive_payment_method(db_with_data, tool):
    """Test error when payment method is inactive."""
    # PAYM-66666666 is inactive
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-87654321",
                "payment_method_id": "PAYM-66666666",
                "amount": 50.00,
                "transaction_type": "One-time Payment"
            }
        )

    assert "inactive" in str(exc_info.value).lower() or "expired" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_process_payment_transaction_created_regardless_of_result(db_with_data, tool):
    """Test that transaction record is created even if payment fails."""
    initial_transaction_count = len(db_with_data.get_all(PaymentTransaction))

    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "payment_method_id": "PAYM-12345678",
            "amount": 100.00,
            "transaction_type": "One-time Payment"
        }
    )

    # Verify a transaction was created
    new_transaction_count = len(db_with_data.get_all(PaymentTransaction))
    assert new_transaction_count == initial_transaction_count + 1

    # Verify the transaction has the correct status
    transaction_id = result["transaction_id"]
    created_tx = db_with_data.get_by_id(PaymentTransaction, transaction_id)
    assert created_tx.payment_status.value in ["Paid", "Failed"]
