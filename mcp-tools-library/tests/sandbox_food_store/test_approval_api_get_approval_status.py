"""Tests for get_approval_status tool."""

import pathlib
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import GetApprovalStatusTool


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


@pytest.mark.anyio
async def test_get_approval_status_pending(db_with_data):
    """Test retrieving pending approval status."""
    tool = GetApprovalStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approval_id": "APR-00012345"}
    )

    assert "approval_data" in result
    approval_data = result["approval_data"]

    assert approval_data["id"] == "APR-00012345"
    assert approval_data["request_type"] == "repair_cost"
    assert approval_data["requester_employee_id"] == "EMP-00012345"
    assert approval_data["approver_employee_id"] == "EMP-00067890"
    assert approval_data["status"] == "pending_store_manager"
    assert approval_data["decision_date"] is None


@pytest.mark.anyio
async def test_get_approval_status_approved(db_with_data):
    """Test retrieving approved approval status."""
    tool = GetApprovalStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approval_id": "APR-00012347"}
    )

    approval_data = result["approval_data"]

    assert approval_data["id"] == "APR-00012347"
    assert approval_data["status"] == "approved"
    assert approval_data["decision_date"] is not None


@pytest.mark.anyio
async def test_get_approval_status_denied(db_with_data):
    """Test retrieving denied approval status."""
    tool = GetApprovalStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approval_id": "APR-00012348"}
    )

    approval_data = result["approval_data"]

    assert approval_data["id"] == "APR-00012348"
    assert approval_data["status"] == "denied"
    assert approval_data["decision_date"] is not None


@pytest.mark.anyio
async def test_get_approval_status_with_amount(db_with_data):
    """Test retrieving approval with amount field."""
    tool = GetApprovalStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approval_id": "APR-00012345"}
    )

    approval_data = result["approval_data"]
    assert "amount" in approval_data
    assert approval_data["amount"] is not None


@pytest.mark.anyio
async def test_get_approval_status_with_case_id(db_with_data):
    """Test retrieving approval with linked case."""
    tool = GetApprovalStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approval_id": "APR-00012345"}
    )

    approval_data = result["approval_data"]
    assert "case_id" in approval_data
    assert approval_data["case_id"] == "500Xx000001GHI1"


@pytest.mark.anyio
async def test_get_approval_status_not_found(db_with_data):
    """Test retrieving non-existent approval."""
    tool = GetApprovalStatusTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {"approval_id": "APR-99999999"}
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_approval_status_all_fields(db_with_data):
    """Test that all expected fields are present in approval_data."""
    tool = GetApprovalStatusTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approval_id": "APR-00012345"}
    )

    approval_data = result["approval_data"]

    # Verify all key fields mentioned in spec
    expected_fields = [
        "id", "request_type", "requester_employee_id", "approver_employee_id",
        "case_id", "amount", "status", "created_date", "decision_date"
    ]

    for field in expected_fields:
        assert field in approval_data, f"Field {field} missing from approval_data"
