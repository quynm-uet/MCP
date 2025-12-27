import pathlib
from decimal import Decimal

import pytest

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.main.models import BillingAccount, BillingCharge, ChargeType
from mcp_tools_library.sandbox_telecom_support.main.tools.billing_apply_billing_credit import ApplyBillingCreditTool


def to_decimal(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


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
    return ApplyBillingCreditTool()


@pytest.mark.anyio
async def test_apply_billing_credit_basic(db_with_data, tool):
    account = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    before_account_balance = account.account_balance
    before_current_balance = account.current_balance

    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "amount": 25.50,
            "description": "Service credit",
        },
    )

    charge_id = result["charge_id"]
    updated_balance = to_decimal(result["updated_account_balance"])

    account_after = db_with_data.get_by_id(BillingAccount, "BILL-12345678")

    assert account_after.account_balance == before_account_balance - Decimal("25.50")
    assert account_after.current_balance == before_current_balance - Decimal("25.50")
    assert updated_balance == account_after.account_balance

    charge = next(c for c in db_with_data.get_all(BillingCharge) if c.id == charge_id)
    assert charge.charge_type == ChargeType.CREDIT_ADJUSTMENT
    assert charge.amount == Decimal("-25.50")
    assert charge.line_id is None


@pytest.mark.anyio
async def test_apply_billing_credit_with_line_id(db_with_data, tool):
    account = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    before_balance = account.account_balance

    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "amount": 10.00,
            "description": "Line issue credit",
            "line_id": "LINE-11111111",
        },
    )

    charge = next(c for c in db_with_data.get_all(BillingCharge) if c.id == result["charge_id"])
    assert charge.line_id == "LINE-11111111"

    account_after = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    assert account_after.account_balance == before_balance - Decimal("10.00")


@pytest.mark.anyio
async def test_apply_billing_credit_allows_negative_balance(db_with_data, tool):
    account = db_with_data.get_by_id(BillingAccount, "BILL-22222222")
    before_balance = account.account_balance

    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-22222222",
            "amount": 400.00,
            "description": "Large credit",
        },
    )

    account_after = db_with_data.get_by_id(BillingAccount, "BILL-22222222")
    assert account_after.account_balance == before_balance - Decimal("400.00")
    assert to_decimal(result["updated_account_balance"]) == account_after.account_balance


@pytest.mark.anyio
async def test_apply_billing_credit_account_not_found(db_with_data, tool):
    with pytest.raises(Tool.ExecutionError):
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-99999999",
                "amount": 25.00,
                "description": "Invalid account",
            },
        )


@pytest.mark.anyio
async def test_apply_billing_credit_negative_amount(db_with_data, tool):
    with pytest.raises(Tool.ExecutionError):
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-12345678",
                "amount": -10.00,
                "description": "Invalid credit",
            },
        )


@pytest.mark.anyio
async def test_apply_billing_credit_zero_amount(db_with_data, tool):
    with pytest.raises(Tool.ExecutionError):
        await tool.run_with_validation(
            db_with_data,
            {
                "billing_account_id": "BILL-12345678",
                "amount": 0.00,
                "description": "Zero credit",
            },
        )


@pytest.mark.anyio
async def test_apply_billing_credit_multiple_credits(db_with_data, tool):
    account = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    before_balance = account.account_balance

    r1 = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "amount": 25.00,
            "description": "First credit",
        },
    )
    r2 = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "amount": 50.00,
            "description": "Second credit",
        },
    )

    assert r1["charge_id"] != r2["charge_id"]

    account_after = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    assert account_after.account_balance == before_balance - Decimal("75.00")

    credit_charges = [
        c for c in db_with_data.get_all(BillingCharge)
        if c.billing_account_id == "BILL-12345678"
        and c.charge_type == ChargeType.CREDIT_ADJUSTMENT
    ]
    assert len(credit_charges) >= 2


@pytest.mark.anyio
async def test_apply_billing_credit_decimal_precision(db_with_data, tool):
    account = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    before_balance = account.account_balance

    result = await tool.run_with_validation(
        db_with_data,
        {
            "billing_account_id": "BILL-12345678",
            "amount": 12.34,
            "description": "Precise credit",
        },
    )

    account_after = db_with_data.get_by_id(BillingAccount, "BILL-12345678")
    assert account_after.account_balance == before_balance - Decimal("12.34")

    charge = next(c for c in db_with_data.get_all(BillingCharge) if c.id == result["charge_id"])
    assert charge.amount == Decimal("-12.34")
