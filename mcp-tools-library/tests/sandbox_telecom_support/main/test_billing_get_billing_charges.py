"""Tests for get_billing_charges tool."""

import pathlib
from datetime import datetime
from decimal import Decimal

import pytest

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.main.models import ChargeType


from mcp_tools_library.sandbox_telecom_support.main.tools.billing_get_billing_charges import GetBillingChargesTool


def parse_z(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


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
    """Create an instance of GetBillingChargesTool."""
    return GetBillingChargesTool()


@pytest.mark.anyio
async def test_get_billing_charges_by_account(db_with_data, tool):
    """Test retrieving all charges for a billing account (fixture-based)."""
    result = await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-12345678"})

    assert isinstance(result["charges"], list)
    # From your billing_charges.json: BILL-12345678 has 3 charges (CHRG-111..., CHRG-222..., CHRG-666...)
    assert len(result["charges"]) == 3

    # Sorted by charged_at desc
    charged_ats = [parse_z(c["charged_at"]) for c in result["charges"]]
    assert charged_ats == sorted(charged_ats, reverse=True)


@pytest.mark.anyio
async def test_get_billing_charges_filtered_by_line_id(db_with_data, tool):
    """Test retrieving charges filtered by line_id."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678", "line_id": "LINE-11111111"},
    )

    assert len(result["charges"]) == 3
    assert all(c["line_id"] == "LINE-11111111" for c in result["charges"])


@pytest.mark.anyio
async def test_get_billing_charges_filtered_by_charge_type(db_with_data, tool):
    """Test retrieving charges filtered by charge_type."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678", "charge_type": "Monthly Service Charge"},
    )

    assert isinstance(result["charges"], list)
    assert len(result["charges"]) == 1
    assert result["charges"][0]["charge_type"] == "Monthly Service Charge"
    assert result["charges"][0]["id"] == "CHRG-11111111"
    assert result["charges"][0]["amount"] == "65.00"


@pytest.mark.anyio
async def test_get_billing_charges_filtered_by_date_range(db_with_data, tool):
    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "start_date": "2024-11-01T00:00:00Z",
            "end_date": "2024-11-30T23:59:59Z",
        },
    )

    assert len(result["charges"]) == 2
    assert all(parse_z("2024-11-01T00:00:00Z") <= parse_z(c["charged_at"]) <= parse_z("2024-11-30T23:59:59Z")
               for c in result["charges"])


@pytest.mark.anyio
async def test_get_billing_charges_account_not_found(db_with_data, tool):
    """Test error when billing account not found."""
    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-99999999"})
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_billing_charges_empty_result(db_with_data, tool):
    """Test empty result when no charges match filters."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678", "line_id": "LINE-99999999"},
    )
    assert result["charges"] == []


@pytest.mark.anyio
async def test_get_billing_charges_different_account(db_with_data, tool):
    """Test retrieving charges for another account (fixture-based)."""
    result = await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-22222222"})

    assert isinstance(result["charges"], list)
    # From your billing_charges.json: BILL-22222222 has exactly 1 charge (CHRG-33333333)
    assert len(result["charges"]) == 1
    assert result["charges"][0]["id"] == "CHRG-33333333"
    assert result["charges"][0]["charge_type"] == "Overage Charge"
    assert result["charges"][0]["amount"] == "50.00"


@pytest.mark.anyio
async def test_get_billing_charges_charge_type_enum_input(db_with_data, tool):
    """Test that enum input also works (if caller passes ChargeType)."""
    result = await tool.run_with_validation(
        db_with_data,
        {"billing_account_id": "BILL-12345678", "charge_type": ChargeType.MONTHLY_SERVICE_CHARGE},
    )
    assert len(result["charges"]) == 1
    assert result["charges"][0]["id"] == "CHRG-11111111"