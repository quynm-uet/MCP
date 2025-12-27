"""Tests for remove_service_line tool."""

import pathlib

import pytest
from mcp_core import Tool

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import LineStatus, ServiceLine
from mcp_tools_library.sandbox_telecom_support.main.tools.account_remove_service_line import RemoveServiceLineTool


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
    """Create an instance of RemoveServiceLineTool."""
    return RemoveServiceLineTool()


@pytest.mark.anyio
async def test_remove_active_service_line(db_with_data, tool):
    """Test removing an active service line."""
    request_data = {
        "line_id": "LINE-00000001",
        "cancellation_reason": "Customer requested cancellation",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None
    assert result["modification_id"].startswith("MOD-")

    # Verify line status was updated
    line = db_with_data.get_by_id(ServiceLine, "LINE-00000001")
    assert line.line_status == LineStatus.cancelled


@pytest.mark.anyio
async def test_remove_suspended_service_line(db_with_data, tool):
    """Test removing a suspended service line."""
    request_data = {
        "line_id": "LINE-00000004",
        "cancellation_reason": "Account closure",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None

    # Verify line status was updated
    line = db_with_data.get_by_id(ServiceLine, "LINE-00000004")
    assert line.line_status == LineStatus.cancelled


@pytest.mark.anyio
async def test_remove_line_with_device_balance(db_with_data, tool):
    """Test removing a line with remaining device balance."""
    request_data = {
        "line_id": "LINE-00000001",
        "cancellation_reason": "Customer requested",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["modification_id"] is not None
    # May have device balance if device installment plan exists for this line


@pytest.mark.anyio
async def test_remove_nonexistent_line(db_with_data, tool):
    """Test removing a non-existent service line."""
    request_data = {"line_id": "LINE-99999999"}

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Service line not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_remove_cancelled_line(db_with_data, tool):
    """Test removing an already cancelled service line."""
    # First cancel the line
    line = db_with_data.get_by_id(ServiceLine, "LINE-00000001")
    line.line_status = LineStatus.cancelled
    db_with_data.update(line)

    # Try to remove it
    request_data = {"line_id": "LINE-00000001"}

    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(db_with_data, request_data)
    assert "Service line cannot be cancelled" in str(exc_info.value)


@pytest.mark.anyio
async def test_remove_line_creates_modification_record(db_with_data, tool):
    """Test that removing a line creates an account modification record."""
    request_data = {
        "line_id": "LINE-00000005",
        "cancellation_reason": "Customer requested",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    # Verify modification was created
    assert result["modification_id"] is not None
    assert result["modification_id"].startswith("MOD-")


@pytest.mark.anyio
async def test_remove_line_includes_all_output_fields(db_with_data, tool):
    """Test that removal response includes required fields."""
    request_data = {
        "line_id": "LINE-00000001",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    # modification_id is always required and present
    assert result["modification_id"] is not None
    # Optional fields may be present or absent depending on whether they have values
    # LINE-00000001 has a device installment plan with balance, so remaining_device_balance should be present
    assert "remaining_device_balance" in result
    # early_termination_fee may not be present if None (e.g., less than 30 days remaining on contract)
