"""Tests for calculate_prorated_charge tool."""

import pathlib
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

import pytest

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.main.models import Plan
from mcp_tools_library.sandbox_telecom_support.main.tools.billing_calculate_prorated_charge import (
    CalculateProratedChargeTool,
)


def to_decimal(v) -> Decimal:
    if isinstance(v, Decimal):
        return v
    return Decimal(str(v))


def parse_z(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def expected_proration(
    old_price: Decimal,
    new_price: Decimal,
    billing_period_start: str,
    billing_period_end: str,
    change_effective_date: str,
):
    billing_start = parse_z(billing_period_start)
    billing_end = parse_z(billing_period_end)
    change_date = parse_z(change_effective_date)

    total_days = Decimal((billing_end - billing_start).days + 1)
    days_before = Decimal((change_date - billing_start).days)
    days_after = Decimal((billing_end - change_date).days + 1)

    old_raw = (old_price * days_before) / total_days
    new_raw = (new_price * days_after) / total_days

    old_out = old_raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    new_out = new_raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    prorated_out = (new_raw - old_raw).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return old_out, new_out, prorated_out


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
    """Create an instance of CalculateProratedChargeTool."""
    return CalculateProratedChargeTool()


@pytest.mark.anyio
async def test_calculate_prorated_charge_upgrade_midcycle(db_with_data, tool):
    """Test calculating prorated charge for plan upgrade at midpoint."""
    request_data = {
        "old_plan_id": "PLAN-22222222",
        "new_plan_id": "PLAN-12345678",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-11-15T00:00:00Z",
    }

    old_plan = db_with_data.get_by_id(Plan, request_data["old_plan_id"])
    new_plan = db_with_data.get_by_id(Plan, request_data["new_plan_id"])
    assert old_plan is not None
    assert new_plan is not None

    exp_old, exp_new, exp_pr = expected_proration(
        old_plan.monthly_price,
        new_plan.monthly_price,
        request_data["billing_period_start"],
        request_data["billing_period_end"],
        request_data["change_effective_date"],
    )

    result = await tool.run_with_validation(db_with_data, request_data)

    assert to_decimal(result["old_plan_portion"]) == exp_old
    assert to_decimal(result["new_plan_portion"]) == exp_new
    assert to_decimal(result["prorated_amount"]) == exp_pr
    assert to_decimal(result["prorated_amount"]) > 0


@pytest.mark.anyio
async def test_calculate_prorated_charge_downgrade(db_with_data, tool):
    """Test calculating prorated charge for plan downgrade."""
    request_data = {
        "old_plan_id": "PLAN-12345678",
        "new_plan_id": "PLAN-22222222",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-11-15T00:00:00Z",
    }

    old_plan = db_with_data.get_by_id(Plan, request_data["old_plan_id"])
    new_plan = db_with_data.get_by_id(Plan, request_data["new_plan_id"])
    assert old_plan is not None
    assert new_plan is not None

    exp_old, exp_new, exp_pr = expected_proration(
        old_plan.monthly_price,
        new_plan.monthly_price,
        request_data["billing_period_start"],
        request_data["billing_period_end"],
        request_data["change_effective_date"],
    )

    result = await tool.run_with_validation(db_with_data, request_data)

    assert to_decimal(result["old_plan_portion"]) == exp_old
    assert to_decimal(result["new_plan_portion"]) == exp_new
    assert to_decimal(result["prorated_amount"]) == exp_pr
    assert to_decimal(result["prorated_amount"]) < 0


@pytest.mark.anyio
async def test_calculate_prorated_charge_first_day(db_with_data, tool):
    """Test prorated charge when change happens on first day."""
    request_data = {
        "old_plan_id": "PLAN-22222222",
        "new_plan_id": "PLAN-12345678",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-11-01T00:00:00Z",
    }

    old_plan = db_with_data.get_by_id(Plan, request_data["old_plan_id"])
    new_plan = db_with_data.get_by_id(Plan, request_data["new_plan_id"])
    assert old_plan is not None
    assert new_plan is not None

    exp_old, exp_new, exp_pr = expected_proration(
        old_plan.monthly_price,
        new_plan.monthly_price,
        request_data["billing_period_start"],
        request_data["billing_period_end"],
        request_data["change_effective_date"],
    )

    result = await tool.run_with_validation(db_with_data, request_data)

    assert to_decimal(result["old_plan_portion"]) == exp_old
    assert to_decimal(result["new_plan_portion"]) == exp_new
    assert to_decimal(result["prorated_amount"]) == exp_pr


@pytest.mark.anyio
async def test_calculate_prorated_charge_last_day(db_with_data, tool):
    """Test prorated charge when change happens on last day."""
    request_data = {
        "old_plan_id": "PLAN-22222222",
        "new_plan_id": "PLAN-12345678",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-11-30T00:00:00Z",
    }

    old_plan = db_with_data.get_by_id(Plan, request_data["old_plan_id"])
    new_plan = db_with_data.get_by_id(Plan, request_data["new_plan_id"])
    assert old_plan is not None
    assert new_plan is not None

    exp_old, exp_new, exp_pr = expected_proration(
        old_plan.monthly_price,
        new_plan.monthly_price,
        request_data["billing_period_start"],
        request_data["billing_period_end"],
        request_data["change_effective_date"],
    )

    result = await tool.run_with_validation(db_with_data, request_data)

    assert to_decimal(result["old_plan_portion"]) == exp_old
    assert to_decimal(result["new_plan_portion"]) == exp_new
    assert to_decimal(result["prorated_amount"]) == exp_pr


@pytest.mark.anyio
async def test_calculate_prorated_charge_same_price(db_with_data, tool):
    """Same plan for old/new should follow tool math; proration may be non-zero."""
    request_data = {
        "old_plan_id": "PLAN-22222222",
        "new_plan_id": "PLAN-22222222",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-11-15T00:00:00Z",
    }

    plan = db_with_data.get_by_id(Plan, request_data["old_plan_id"])
    assert plan is not None

    exp_old, exp_new, exp_pr = expected_proration(
        plan.monthly_price,
        plan.monthly_price,
        request_data["billing_period_start"],
        request_data["billing_period_end"],
        request_data["change_effective_date"],
    )

    result = await tool.run_with_validation(db_with_data, request_data)

    assert to_decimal(result["old_plan_portion"]) == exp_old
    assert to_decimal(result["new_plan_portion"]) == exp_new
    assert to_decimal(result["prorated_amount"]) == exp_pr


@pytest.mark.anyio
async def test_calculate_prorated_charge_old_plan_not_found(db_with_data, tool):
    """Test error when old plan not found."""
    request_data = {
        "old_plan_id": "PLAN-99999999",
        "new_plan_id": "PLAN-12345678",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-11-15T00:00:00Z",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)

    # Tool message: "One or both plan IDs not found."
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_calculate_prorated_charge_new_plan_not_found(db_with_data, tool):
    """Test error when new plan not found."""
    request_data = {
        "old_plan_id": "PLAN-12345678",
        "new_plan_id": "PLAN-99999999",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-11-15T00:00:00Z",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_calculate_prorated_charge_date_before_billing_period(db_with_data, tool):
    """Test error when effective date is before billing period."""
    request_data = {
        "old_plan_id": "PLAN-22222222",
        "new_plan_id": "PLAN-12345678",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-10-31T00:00:00Z",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)

    # Tool message: "Invalid date parameters (effective date outside billing period)."
    assert "outside billing period" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_calculate_prorated_charge_date_after_billing_period(db_with_data, tool):
    """Test error when effective date is after billing period."""
    request_data = {
        "old_plan_id": "PLAN-22222222",
        "new_plan_id": "PLAN-12345678",
        "billing_period_start": "2024-11-01T00:00:00Z",
        "billing_period_end": "2024-11-30T23:59:59Z",
        "change_effective_date": "2024-12-01T00:00:00Z",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)

    assert "outside billing period" in str(exc_info.value).lower()