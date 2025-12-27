import pathlib
import pytest
from decimal import Decimal

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.cost_api_get_replacement_cost import (
    GetReplacementCostTool,
    GetReplacementCostInput,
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
    return GetReplacementCostTool()


@pytest.mark.anyio
async def test_get_replacement_cost_espresso_machine(db, tool):
    """Returns replacement cost for espresso machine."""

    request = GetReplacementCostInput(
        asset_type=EquipmentType.ESPRESSO_MACHINE,
        model="Mastrena II",
    )

    result = await tool.run_with_validation(db, request)

    assert Decimal(result["replacement_cost"]) == Decimal("18000.00")
    assert Decimal(result["installation_cost"]) == Decimal("2700.00")
    assert Decimal(result["total_cost"]) == Decimal("20700.00")
    assert result["lead_time_days"] == 21


@pytest.mark.anyio
async def test_get_replacement_cost_pos_terminal(db, tool):
    """Returns replacement cost for POS terminal."""

    request = GetReplacementCostInput(
        asset_type=EquipmentType.POS_TERMINAL,
    )

    result = await tool.run_with_validation(db, request)

    assert Decimal(result["replacement_cost"]) == Decimal("2000.00")
    assert Decimal(result["installation_cost"]) == Decimal("200.00")
    assert Decimal(result["total_cost"]) == Decimal("2200.00")
    assert result["lead_time_days"] == 10


@pytest.mark.anyio
async def test_get_replacement_cost_refrigerator(db, tool):
    """Returns replacement cost for refrigerator."""

    request = GetReplacementCostInput(
        asset_type=EquipmentType.REFRIGERATOR,
    )

    result = await tool.run_with_validation(db, request)

    assert Decimal(result["replacement_cost"]) == Decimal("6000.00")
    assert Decimal(result["installation_cost"]) == Decimal("1080.00")
    assert Decimal(result["total_cost"]) == Decimal("7080.00")


@pytest.mark.anyio
async def test_get_replacement_cost_asset_type_not_supported(db, tool):
    """Fails when no replacement policy exists."""

    request = GetReplacementCostInput(
        asset_type=EquipmentType.OTHER,
    )

    with pytest.raises(tool.ExecutionError, match="No replacement cost data"):
        await tool.run_with_validation(db, request)
