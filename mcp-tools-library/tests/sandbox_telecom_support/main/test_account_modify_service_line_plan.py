"""Tests for modify_service_line_plan tool."""

import pathlib

import pytest
from mcp_core import Tool

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import ServiceLine
from mcp_tools_library.sandbox_telecom_support.main.tools.account_modify_service_line_plan import (
    ModifyServiceLinePlanTool,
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
            "account": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    """Create an instance of ModifyServiceLinePlanTool."""
    return ModifyServiceLinePlanTool()


@pytest.mark.anyio
async def test_modify_plan_upgrade(db_with_data, tool):
    """Test upgrading service plan."""
    request_data = {
        "line_id": "LINE-00000001",
        "new_plan_id": "PLAN-00000003",
        "immediate_change": False,
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None
    assert result["modification_id"].startswith("MOD-")

    # Verify plan was updated
    line = db_with_data.get_by_id(ServiceLine, "LINE-00000001")
    assert line.plan_id == "PLAN-00000003"


@pytest.mark.anyio
async def test_modify_plan_downgrade(db_with_data, tool):
    """Test downgrading service plan."""
    request_data = {
        "line_id": "LINE-00000006",
        "new_plan_id": "PLAN-00000001",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None

    # Verify plan was updated
    line = db_with_data.get_by_id(ServiceLine, "LINE-00000006")
    assert line.plan_id == "PLAN-00000001"


@pytest.mark.anyio
async def test_modify_plan_invalid_line(db_with_data, tool):
    """Test modifying plan with invalid line ID."""
    request_data = {
        "line_id": "LINE-99999999",
        "new_plan_id": "PLAN-00000002",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Service line not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_modify_plan_invalid_plan(db_with_data, tool):
    """Test modifying to an invalid plan."""
    request_data = {
        "line_id": "LINE-00000001",
        "new_plan_id": "PLAN-99999999",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Plan not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_modify_plan_immediate_change(db_with_data, tool):
    """Test immediate plan change with proration."""
    request_data = {
        "line_id": "LINE-00000006",
        "new_plan_id": "PLAN-00000007",
        "immediate_change": True,
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None
    # Proration should be calculated for immediate change
    assert "prorated_amount" in result


@pytest.mark.anyio
async def test_modify_plan_creates_modification_record(db_with_data, tool):
    """Test that modifying a plan creates an account modification record."""
    request_data = {
        "line_id": "LINE-00000002",
        "new_plan_id": "PLAN-00000002",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None
    assert result["modification_id"].startswith("MOD-")


@pytest.mark.anyio
async def test_modify_plan_with_effective_date(db_with_data, tool):
    """Test modifying plan with specific effective date."""
    request_data = {
        "line_id": "LINE-00000006",
        "new_plan_id": "PLAN-00000007",
        "effective_date": "2024-12-01T00:00:00Z",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None


@pytest.mark.anyio
async def test_modify_plan_response_structure(db_with_data, tool):
    """Test that modification response has required fields."""
    request_data = {
        "line_id": "LINE-00000006",
        "new_plan_id": "PLAN-00000007",
        "immediate_change": True,
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    # modification_id is always required
    assert result["modification_id"] is not None
    assert result["modification_id"].startswith("MOD-")

    # prorated_amount is included when immediate_change=True
    assert "prorated_amount" in result
    # Optional fields are excluded from response when None
