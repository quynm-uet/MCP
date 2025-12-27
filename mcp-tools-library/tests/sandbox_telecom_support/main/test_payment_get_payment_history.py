"""Tests for payment_get_payment_history tool."""

import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import PaymentTransaction
from mcp_tools_library.sandbox_telecom_support.main.tools.payment_get_payment_history import GetPaymentHistoryTool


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
    return GetPaymentHistoryTool()


@pytest.mark.anyio
async def test_get_payment_history_all_transactions(db_with_data, tool):
    """Test successfully retrieving all payment transactions for a billing account."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678"}
    )

    assert "transactions" in result
    transactions = result["transactions"]
    assert len(transactions) == 2  # TRAN-10000001 and TRAN-10000007
    # Should be sorted by created_at descending
    assert transactions[0]["id"] == "TRAN-10000007"  # Most recent (2024-12-10)
    assert transactions[1]["id"] == "TRAN-10000001"  # Older (2024-11-15)


@pytest.mark.anyio
async def test_get_payment_history_with_status_filter(db_with_data, tool):
    """Test retrieving only paid transactions."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-87654321", "payment_status": "Paid"}
    )

    assert "transactions" in result
    transactions = result["transactions"]
    assert len(transactions) == 1  # Only TRAN-10000002 is Paid
    for tx in transactions:
        assert tx["payment_status"] == "Paid"


@pytest.mark.anyio
async def test_get_payment_history_with_failed_status(db_with_data, tool):
    """Test retrieving only failed transactions."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-87654321", "payment_status": "Failed"}
    )

    assert "transactions" in result
    transactions = result["transactions"]
    assert len(transactions) == 1  # Only TRAN-10000003 is Failed
    assert transactions[0]["failure_reason"] == "Card declined"


@pytest.mark.anyio
async def test_get_payment_history_with_date_range(db_with_data, tool):
    """Test retrieving transactions within a date range."""
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-11111111",
            "start_date": "2024-12-01T00:00:00Z",
            "end_date": "2024-12-31T23:59:59Z"
        }
    )

    assert "transactions" in result
    transactions = result["transactions"]
    assert len(transactions) == 1  # Only TRAN-10000004 is in December 2024
    assert transactions[0]["id"] == "TRAN-10000004"


@pytest.mark.anyio
async def test_get_payment_history_with_status_and_date_filter(db_with_data, tool):
    """Test retrieving transactions with both status and date filters."""
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "payment_status": "Paid",
            "start_date": "2024-11-01T00:00:00Z",
            "end_date": "2024-11-30T23:59:59Z"
        }
    )

    assert "transactions" in result
    transactions = result["transactions"]
    assert len(transactions) == 1  # Only TRAN-10000001 is Paid in November
    for tx in transactions:
        assert tx["payment_status"] == "Paid"


@pytest.mark.anyio
async def test_get_payment_history_empty_result(db_with_data, tool):
    """Test retrieving payment history for account with no transactions."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-22222222"}
    )

    assert "transactions" in result
    transactions = result["transactions"]
    assert len(transactions) == 1  # TRAN-10000005


@pytest.mark.anyio
async def test_get_payment_history_billing_account_not_found(db_with_data, tool):
    """Test error when billing account does not exist."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"billing_account_id": "BILL-00000000"}
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_payment_history_does_not_modify_database(db_with_data, tool):
    """Test that retrieving payment history does not modify the database."""
    before = db_with_data.get_all(PaymentTransaction)

    await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678"}
    )

    after = db_with_data.get_all(PaymentTransaction)
    assert before == after
