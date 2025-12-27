"""Tests for calculate_early_termination_fee tool."""

import pathlib

import pytest
from mcp_core import Tool

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.tools.account_calculate_early_termination_fee import (
    CalculateEarlyTerminationFeeTool,
)
from datetime import datetime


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
    """Create an instance of CalculateEarlyTerminationFeeTool."""
    return CalculateEarlyTerminationFeeTool()


@pytest.mark.anyio
async def test_calculate_fee_with_active_contract(db_with_data, tool):
    """Test calculating fee with an active contract."""
    current_date = datetime.now()
    request_data = {
        "line_id": "LINE-00000001",
        "cancellation_date": current_date.isoformat() + "Z",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["early_termination_fee"] >= 0
    assert "months_remaining" in result
    assert "has_device_discount" in result
    assert isinstance(result["has_device_discount"], bool)


@pytest.mark.anyio
async def test_calculate_fee_nonexistent_line(db_with_data, tool):
    """Test calculating fee for non-existent line."""
    request_data = {
        "line_id": "LINE-99999999",
        "cancellation_date": datetime.now().isoformat() + "Z",
    }

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Service line not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_calculate_fee_response_structure(db_with_data, tool):
    """Test that fee calculation returns all required fields."""
    current_date = datetime.now()
    request_data = {
        "line_id": "LINE-00000001",
        "cancellation_date": current_date.isoformat() + "Z",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "early_termination_fee" in result
    assert "months_remaining" in result
    assert "has_device_discount" in result
    assert isinstance(result["early_termination_fee"], (int, float))
    assert isinstance(result["months_remaining"], int)


@pytest.mark.anyio
async def test_calculate_fee_with_device_installment(db_with_data, tool):
    """Test fee calculation identifies device discount."""
    current_date = datetime.now()
    request_data = {
        "line_id": "LINE-00000001",
        "cancellation_date": current_date.isoformat() + "Z",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    # Device 1 has installment plan
    assert result["has_device_discount"] is True


@pytest.mark.anyio
async def test_calculate_fee_pending_activation_line(db_with_data, tool):
    """Test fee calculation for pending activation line."""
    current_date = datetime.now()
    request_data = {
        "line_id": "LINE-00000007",
        "cancellation_date": current_date.isoformat() + "Z",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    # Should still calculate fee if contract exists
    assert result["early_termination_fee"] >= 0


@pytest.mark.anyio
async def test_calculate_fee_home_internet_line(db_with_data, tool):
    """Test fee calculation for home internet service line."""
    current_date = datetime.now()
    request_data = {
        "line_id": "LINE-00000003",
        "cancellation_date": current_date.isoformat() + "Z",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["early_termination_fee"] >= 0
    assert "months_remaining" in result


@pytest.mark.anyio
async def test_calculate_fee_multiple_lines(db_with_data, tool):
    """Test that fee calculations for different lines work correctly."""
    current_date = datetime.now()

    # Test line 1
    request_data1 = {
        "line_id": "LINE-00000001",
        "cancellation_date": current_date.isoformat() + "Z",
    }
    result1 = await tool.run_with_validation(db_with_data, request_data1)
    assert result1["early_termination_fee"] >= 0

    # Test different line
    request_data2 = {
        "line_id": "LINE-00000002",
        "cancellation_date": current_date.isoformat() + "Z",
    }
    result2 = await tool.run_with_validation(db_with_data, request_data2)
    assert result2["early_termination_fee"] >= 0
