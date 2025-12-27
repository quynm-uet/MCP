"""Tests for get_device_installment_plan tool."""

import pathlib

import pytest

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.main.tools.billing_get_device_installment_plan import (
    GetDeviceInstallmentPlanTool,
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
            "billing": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    """Create an instance of GetDeviceInstallmentPlanTool."""
    return GetDeviceInstallmentPlanTool()


@pytest.mark.anyio
async def test_get_device_installment_plan_by_device_id(db_with_data, tool):
    """Test retrieving installment plan by device_id."""
    result = await tool.run_with_validation(db_with_data, {"device_id": "DEV-11111111"})

    assert result.get("installment_plan") is not None
    plan = result["installment_plan"]
    assert plan["device_id"] == "DEV-11111111"


@pytest.mark.anyio
async def test_get_device_installment_plan_by_line_id(db_with_data, tool):
    """Test retrieving installment plan by line_id."""
    result = await tool.run_with_validation(db_with_data, {"line_id": "LINE-22222222"})

    assert result.get("installment_plan") is not None
    plan = result["installment_plan"]
    assert plan["line_id"] == "LINE-22222222"


@pytest.mark.anyio
async def test_get_device_installment_plan_by_billing_account_id(db_with_data, tool):
    """Test retrieving most recent installment plan by billing_account_id (and account must exist)."""
    result = await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-12345678"})

    assert result.get("installment_plan") is not None
    plan = result["installment_plan"]
    assert plan["billing_account_id"] == "BILL-12345678"


@pytest.mark.anyio
async def test_get_device_installment_plan_not_found_device_returns_null(db_with_data, tool):
    """Test returns null when device has no installment plan."""
    result = await tool.run_with_validation(db_with_data, {"device_id": "DEV-99999999"})
    assert result.get("installment_plan") is None


@pytest.mark.anyio
async def test_get_device_installment_plan_not_found_line_returns_null(db_with_data, tool):
    """Test returns null when line has no installment plan."""
    result = await tool.run_with_validation(db_with_data, {"line_id": "LINE-99999999"})
    assert result.get("installment_plan") is None


@pytest.mark.anyio
async def test_get_device_installment_plan_billing_account_not_found_404(db_with_data, tool):
    """Test error when billing account not found (only for billing_account_id lookup)."""
    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, {"billing_account_id": "BILL-99999999"})
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_device_installment_plan_prefers_device_id(db_with_data, tool):
    """Test that device_id is preferred when multiple parameters provided."""
    result = await tool.run_with_validation(
        db_with_data,
        {"device_id": "DEV-11111111", "line_id": "LINE-22222222", "billing_account_id": "BILL-12345678"},
    )

    assert result.get("installment_plan") is not None
    plan = result["installment_plan"]
    assert plan["device_id"] == "DEV-11111111"


@pytest.mark.anyio
async def test_get_device_installment_plan_prefers_line_id_over_billing_account_id(db_with_data, tool):
    """Test that line_id is preferred over billing_account_id when device_id is not provided."""
    result = await tool.run_with_validation(
        db_with_data,
        {"line_id": "LINE-22222222", "billing_account_id": "BILL-12345678"},
    )

    assert result.get("installment_plan") is not None
    plan = result["installment_plan"]
    assert plan["line_id"] == "LINE-22222222"