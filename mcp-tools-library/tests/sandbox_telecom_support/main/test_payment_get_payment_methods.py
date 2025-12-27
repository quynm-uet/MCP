"""Tests for payment_get_payment_methods tool."""

import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import PaymentMethod
from mcp_tools_library.sandbox_telecom_support.main.tools.payment_get_payment_methods import GetPaymentMethodsTool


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
    return GetPaymentMethodsTool()


@pytest.mark.anyio
async def test_get_payment_methods_success(db_with_data, tool):
    """Test successfully retrieving all payment methods for a billing account."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678"}
    )

    assert "payment_methods" in result
    payment_methods = result["payment_methods"]
    assert len(payment_methods) == 2  # PAYM-12345678 and PAYM-55555555
    # Should be sorted by is_primary descending, then created_at descending
    assert payment_methods[0]["id"] == "PAYM-12345678"  # is_primary=True
    assert payment_methods[0]["is_primary"] is True


@pytest.mark.anyio
async def test_get_payment_methods_with_active_filter(db_with_data, tool):
    """Test retrieving only active payment methods."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-87654321", "is_active": True}
    )

    assert "payment_methods" in result
    payment_methods = result["payment_methods"]
    assert len(payment_methods) == 1  # Only PAYM-87654321 is active
    for pm in payment_methods:
        assert pm["is_active"] is True


@pytest.mark.anyio
async def test_get_payment_methods_with_inactive_filter(db_with_data, tool):
    """Test retrieving only inactive payment methods."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-87654321", "is_active": False}
    )

    assert "payment_methods" in result
    payment_methods = result["payment_methods"]
    assert len(payment_methods) == 1  # Only PAYM-66666666 is inactive
    assert payment_methods[0]["is_active"] is False
    assert payment_methods[0]["id"] == "PAYM-66666666"


@pytest.mark.anyio
async def test_get_payment_methods_empty_result(db_with_data, tool):
    """Test retrieving payment methods for account with no payment methods."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-33333333"}
    )

    assert "payment_methods" in result
    payment_methods = result["payment_methods"]
    assert len(payment_methods) == 0


@pytest.mark.anyio
async def test_get_payment_methods_billing_account_not_found(db_with_data, tool):
    """Test error when billing account does not exist."""
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"billing_account_id": "BILL-00000000"}
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_payment_methods_does_not_modify_database(db_with_data, tool):
    """Test that retrieving payment methods does not modify the database."""
    before = db_with_data.get_all(PaymentMethod)

    await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678"}
    )

    after = db_with_data.get_all(PaymentMethod)
    assert before == after
