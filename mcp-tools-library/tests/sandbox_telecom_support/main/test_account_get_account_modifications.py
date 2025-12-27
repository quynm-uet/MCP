"""Tests for get_account_modifications tool."""

import pathlib

import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.tools.account_get_account_modifications import (
    GetAccountModificationsTool,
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
    """Create an instance of GetAccountModificationsTool."""
    return GetAccountModificationsTool()


@pytest.mark.anyio
async def test_get_all_modifications_for_account(db_with_data, tool):
    """Test retrieving all modifications for an account."""
    request_data = {"billing_account_id": "BILL-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "modifications" in result
    assert len(result["modifications"]) >= 1
    assert all(m["billing_account_id"] == "BILL-00000001" for m in result["modifications"])


@pytest.mark.anyio
async def test_get_modifications_by_customer_profile(db_with_data, tool):
    """Test retrieving modifications filtered by customer profile ID."""
    request_data = {"customer_profile_id": "CUST-00000002"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "modifications" in result
    assert len(result["modifications"]) >= 1
    assert all(m["customer_profile_id"] == "CUST-00000002" for m in result["modifications"])


@pytest.mark.anyio
async def test_get_modifications_by_line_id(db_with_data, tool):
    """Test retrieving modifications filtered by line ID."""
    request_data = {"line_id": "LINE-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "modifications" in result
    assert len(result["modifications"]) >= 1
    assert all(m["line_id"] == "LINE-00000001" for m in result["modifications"])


@pytest.mark.anyio
async def test_get_modifications_by_type(db_with_data, tool):
    """Test retrieving modifications filtered by type."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "modification_type": "Plan Change",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "modifications" in result
    assert len(result["modifications"]) >= 1
    assert all(m["modification_type"] == "Plan Change" for m in result["modifications"])


@pytest.mark.anyio
async def test_get_modifications_sorted_by_date_descending(db_with_data, tool):
    """Test that modifications are sorted by date descending."""
    request_data = {"billing_account_id": "BILL-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    created_dates = [m["created_at"] for m in result["modifications"]]
    assert created_dates == sorted(created_dates, reverse=True)


@pytest.mark.anyio
async def test_get_modifications_empty_result(db_with_data, tool):
    """Test retrieving modifications with no matches."""
    request_data = {"billing_account_id": "BILL-99999999"}

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "modifications" in result
    assert len(result["modifications"]) == 0


@pytest.mark.anyio
async def test_get_modifications_combined_filters(db_with_data, tool):
    """Test retrieving modifications with multiple filters."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "modification_type": "Service Cancellation",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    assert "modifications" in result


@pytest.mark.anyio
async def test_get_modifications_includes_all_fields(db_with_data, tool):
    """Test that modifications include all required fields."""
    request_data = {"billing_account_id": "BILL-00000001"}

    result = await tool.run_with_validation(db_with_data, request_data)

    modification = result["modifications"][0]
    assert modification["id"] is not None
    assert modification["billing_account_id"] is not None
    assert modification["customer_profile_id"] is not None
    assert modification["modification_type"] is not None
    assert modification["modification_status"] is not None
    assert modification["created_at"] is not None
    assert modification["updated_at"] is not None


@pytest.mark.anyio
async def test_get_modifications_with_plan_change_details(db_with_data, tool):
    """Test that plan change modifications include old and new plan IDs."""
    request_data = {
        "billing_account_id": "BILL-00000001",
        "modification_type": "Plan Change",
    }

    result = await tool.run_with_validation(db_with_data, request_data)

    modification = result["modifications"][0]
    assert modification["old_plan_id"] is not None
    assert modification["new_plan_id"] is not None
