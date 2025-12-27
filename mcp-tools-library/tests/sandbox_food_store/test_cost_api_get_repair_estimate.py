import pathlib
import pytest
from decimal import Decimal

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.cost_api_get_repair_estimate import (
    GetRepairEstimateTool,
    GetRepairEstimateInput,
)
from mcp_tools_library.sandbox_food_store.models import EquipmentType


@pytest.fixture
def db():
    base_dir = pathlib.Path(__file__).resolve().parents[2]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        },
    )


@pytest.fixture
def tool():
    return GetRepairEstimateTool()


@pytest.mark.anyio
async def test_get_repair_estimate_espresso_machine(db, tool):
    """Returns repair estimate for espresso machine."""

    request = GetRepairEstimateInput(
        asset_type=EquipmentType.ESPRESSO_MACHINE,
        problem_category="grinder_blockage",
    )

    result = await tool.run_with_validation(db, request)

    assert Decimal(result["estimated_cost_min"]) == Decimal("200.00")
    assert Decimal(result["estimated_cost_max"]) == Decimal("800.00")
    assert result["labor_hours"] == 2
    assert "grinder burrs" in result["typical_parts"]


@pytest.mark.anyio
async def test_get_repair_estimate_refrigerator(db, tool):
    """Returns repair estimate for refrigerator."""

    request = GetRepairEstimateInput(
        asset_type=EquipmentType.REFRIGERATOR,
        problem_category="temperature_alarm",
    )

    result = await tool.run_with_validation(db, request)

    assert Decimal(result["estimated_cost_min"]) == Decimal("300.00")
    assert Decimal(result["estimated_cost_max"]) == Decimal("1500.00")
    assert result["labor_hours"] == 3


@pytest.mark.anyio
async def test_get_repair_estimate_with_vendor_id(db, tool):
    """Vendor ID does not affect estimate (policy-based)."""

    request = GetRepairEstimateInput(
        asset_type=EquipmentType.POS_TERMINAL,
        problem_category="card_reader_failure",
        vendor_id="VND-00012345",
    )

    result = await tool.run_with_validation(db, request)

    assert Decimal(result["estimated_cost_min"]) == Decimal("100.00")
    assert Decimal(result["estimated_cost_max"]) == Decimal("400.00")
    assert result["labor_hours"] == 1


@pytest.mark.anyio
async def test_get_repair_estimate_asset_type_not_supported(db, tool):
    """Fails when no repair policy exists for asset type."""

    request = GetRepairEstimateInput(
        asset_type=EquipmentType.OTHER,
        problem_category="unknown_issue",
    )

    with pytest.raises(tool.ExecutionError, match="No repair estimate available"):
        await tool.run_with_validation(db, request)
