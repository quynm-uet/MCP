import pathlib
import pytest
from datetime import datetime, timezone

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.food_safety_api_log_temperature_deviation import (
    LogTemperatureDeviationTool,
    LogTemperatureDeviationInput,
)
from mcp_tools_library.sandbox_food_store.models import TemperatureLog


@pytest.fixture
def db_with_data():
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
    return LogTemperatureDeviationTool()


@pytest.mark.anyio
async def test_log_temperature_deviation_success(db_with_data, tool):

    request = LogTemperatureDeviationInput(
        asset_id="AST-00012345",
        store_number="STR-00001234",
        current_temp_f=48,
        required_temp_min_f=33,
        required_temp_max_f=40,
        timestamp=datetime(2025, 12, 8, 10, 0, tzinfo=timezone.utc),
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["alert_status"] == "active"
    assert result["deviation_id"].startswith("TEMP-DEV-")

    logs = db_with_data.get_all(TemperatureLog)
    created = next(
        log for log in logs if log.id == result["deviation_id"]
    )

    assert created.is_deviation is True
    assert created.asset_id == request.asset_id


@pytest.mark.anyio
async def test_log_temperature_deviation_asset_not_found(db_with_data, tool):
    request = LogTemperatureDeviationInput(
        asset_id="AST-NOT-EXIST",
        store_number="STR-00001234",
        current_temp_f=50,
        required_temp_min_f=33,
        required_temp_max_f=40,
        timestamp=datetime(2025, 12, 8, 11, 0, tzinfo=timezone.utc),
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
