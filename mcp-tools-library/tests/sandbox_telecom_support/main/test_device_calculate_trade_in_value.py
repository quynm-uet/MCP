import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import (
    DeviceCondition,
    Device,
)
from mcp_tools_library.sandbox_telecom_support.main.tools.device_calculate_trade_in_value import (
    CalculateTradeInValueTool,
    CalculateTradeInValueInput,
)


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
            "sandbox_telecom_support": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    return CalculateTradeInValueTool()


@pytest.mark.anyio
async def test_trade_in_success_good_condition(db_with_data, tool):
    """Test successful trade-in calculation for device with good condition and no installment plan."""
    request = CalculateTradeInValueInput(
        device_id="DEV-00000004",  # Device with paid-off installment plan (remaining_balance: 0.00)
        device_condition=DeviceCondition.good,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["is_eligible"] is True
    assert result["trade_in_value"] > 0
    assert "eligibility_reason" not in result


@pytest.mark.anyio
async def test_trade_in_poor_condition_not_eligible(db_with_data, tool):
    request = CalculateTradeInValueInput(
        device_id="DEV-00000003",
        device_condition=DeviceCondition.poor,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["is_eligible"] is False
    assert result["trade_in_value"] == 0


@pytest.mark.anyio
async def test_trade_in_damaged_condition_not_eligible(db_with_data, tool):
    request = CalculateTradeInValueInput(
        device_id="DEV-00000005",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["is_eligible"] is False
    assert result["trade_in_value"] == 0


@pytest.mark.anyio
async def test_trade_in_with_active_installment_plan_not_eligible(db_with_data, tool):
    """Test that device with active installment plan (remaining_balance > 0) is not eligible for trade-in."""
    request = CalculateTradeInValueInput(
        device_id="DEV-00000001",  # Device with active installment plan (remaining_balance: 949.99)
        device_condition=DeviceCondition.good,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["is_eligible"] is False
    assert result["trade_in_value"] == 0
    assert result["eligibility_reason"] == "Device has active installment plan"


@pytest.mark.anyio
async def test_trade_in_device_not_found(db_with_data, tool):
    request = CalculateTradeInValueInput(
        device_id="DEV-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_trade_in_does_not_modify_database(db_with_data, tool):
    """Verify that trade-in calculation does not modify database state."""
    before = db_with_data.get_all(Device)

    request = CalculateTradeInValueInput(
        device_id="DEV-00000004",  # Use device without active installment plan
    )

    await tool.run_with_validation(db_with_data, request)

    after = db_with_data.get_all(Device)

    assert before == after
