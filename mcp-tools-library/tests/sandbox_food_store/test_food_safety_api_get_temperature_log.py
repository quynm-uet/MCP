import pathlib
from datetime import datetime, timezone

import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.food_safety_api_get_temperature_log import (
    GetTemperatureLogTool,
    GetTemperatureLogInput,
)
from mcp_tools_library.sandbox_food_store.models import (
    TemperatureLog,
)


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
    return GetTemperatureLogTool()


@pytest.mark.anyio
async def test_get_temperature_log_success(db_with_data, tool):
    """Successfully retrieves temperature logs for an asset."""

    request = GetTemperatureLogInput(
        asset_id="AST-00012345",
    )

    result = await tool.run_with_validation(db_with_data, request)

    readings = result["temperature_readings"]

    assert len(readings) > 0
    assert all(r["asset_id"] == "AST-00012345" for r in readings)

    timestamps = [r["timestamp"] for r in readings]
    assert timestamps == sorted(timestamps, reverse=True)


@pytest.mark.anyio
async def test_get_temperature_log_with_date_range(db_with_data, tool):
    """Filters temperature logs by date range."""

    request = GetTemperatureLogInput(
        asset_id="AST-00012345",
        start_date=datetime(2025, 12, 1, tzinfo=timezone.utc),
        end_date=datetime(2025, 12, 31, tzinfo=timezone.utc),
    )

    result = await tool.run_with_validation(db_with_data, request)
    readings = result["temperature_readings"]

    assert len(readings) > 0

    for log in readings:
        timestamp = datetime.fromisoformat(
            log["timestamp"].replace("Z", "+00:00")
        )

        assert timestamp >= request.start_date
        assert timestamp <= request.end_date


@pytest.mark.anyio
async def test_get_temperature_log_asset_not_found(db_with_data, tool):
    """Fails when asset does not exist."""

    request = GetTemperatureLogInput(
        asset_id="AST-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_get_temperature_log_no_readings(db_with_data, tool):
    """Fails when asset exists but has no temperature logs."""

    request = GetTemperatureLogInput(
        asset_id="AST-00099999",
    )

    with pytest.raises(tool.ExecutionError, match="No temperature readings"):
        await tool.run_with_validation(db_with_data, request)
