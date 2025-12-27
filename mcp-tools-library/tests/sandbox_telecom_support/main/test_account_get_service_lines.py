"""Tests for get_service_lines tool."""

import pathlib

import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.tools.account_get_service_lines import GetServiceLinesTool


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
    """Create an instance of GetServiceLinesTool."""
    return GetServiceLinesTool()


@pytest.mark.anyio
async def test_get_all_service_lines(db_with_data, tool):
    """Test retrieving all service lines for an account."""
    request_data = {"billing_account_id": "BILL-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "service_lines" in result
    assert len(result["service_lines"]) >= 2


@pytest.mark.anyio
async def test_get_service_lines_by_status(db_with_data, tool):
    """Test retrieving service lines filtered by status."""
    request_data = {"billing_account_id": "BILL-00000001", "line_status": "Active"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["service_lines"]) >= 1
    assert all(line["line_status"] == "Active" for line in result["service_lines"])


@pytest.mark.anyio
async def test_get_service_line_by_id(db_with_data, tool):
    """Test retrieving a specific service line by ID."""
    request_data = {"line_id": "LINE-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["service_lines"]) == 1
    assert result["service_lines"][0]["line_id"] == "LINE-00000001"


@pytest.mark.anyio
async def test_get_service_lines_by_customer_profile(db_with_data, tool):
    """Test retrieving service lines filtered by customer profile ID."""
    request_data = {"customer_profile_id": "CUST-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["service_lines"]) >= 1
    assert all(
        line["customer_profile_id"] == "CUST-00000001"
        for line in result["service_lines"]
    )


@pytest.mark.anyio
async def test_get_service_lines_empty_result(db_with_data, tool):
    """Test retrieving service lines with no matches."""
    request_data = {"billing_account_id": "BILL-99999999"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert result["service_lines"] is not None
    assert len(result["service_lines"]) == 0


@pytest.mark.anyio
async def test_get_service_lines_multiple_filters(db_with_data, tool):
    """Test retrieving service lines with multiple filters."""
    request_data = {
        "billing_account_id": "BILL-00000004",
        "line_status": "Suspended",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert len(result["service_lines"]) >= 1
    assert all(line["line_status"] == "Suspended" for line in result["service_lines"])


@pytest.mark.anyio
async def test_service_lines_includes_all_fields(db_with_data, tool):
    """Test that service lines include all required fields."""
    request_data = {"line_id": "LINE-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    line = result["service_lines"][0]
    assert line["line_id"] is not None
    assert line["billing_account_id"] is not None
    assert line["customer_profile_id"] is not None
    assert line["line_status"] is not None
    assert line["service_type"] is not None
    assert line["plan_id"] is not None
