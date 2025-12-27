"""Tests for create_approval_request tool."""

import pathlib
import pytest
from decimal import Decimal
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import CreateApprovalRequestTool
from mcp_tools_library.sandbox_food_store.models import (
    ApprovalRequest,
    ApprovalStatus,
    Employee,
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


@pytest.mark.anyio
async def test_create_approval_request_low_amount(db_with_data):
    """Test creating approval request with low amount (store manager level)."""
    tool = CreateApprovalRequestTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "request_type": "repair_cost",
            "requester_id": "EMP-00012345",
            "approver_id": "EMP-00067890",
            "amount": 1500.00,
            "case_id": "500Xx000004ABC1",
            "details": "Espresso machine repair - compressor replacement"
        }
    )

    assert "approval_id" in result
    assert result["approval_id"].startswith("APR-")
    assert result["status"] == "pending_store_manager"

    # Verify approval was created
    approval = db_with_data.get_by_id(ApprovalRequest, result["approval_id"])
    assert approval is not None
    assert approval.request_type.value == "repair_cost"
    assert approval.amount == Decimal("1500.00")


@pytest.mark.anyio
async def test_create_approval_request_high_amount(db_with_data):
    """Test creating approval request with high amount (district manager level)."""
    tool = CreateApprovalRequestTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "request_type": "equipment_replacement",
            "requester_id": "EMP-00055555",
            "approver_id": "EMP-00099999",
            "amount": 7500.00,
            "case_id": "500Xx000004ABC2"
        }
    )

    assert result["status"] == "pending_district_manager"

    approval = db_with_data.get_by_id(ApprovalRequest, result["approval_id"])
    assert approval.status == ApprovalStatus.PENDING_DISTRICT_MANAGER


@pytest.mark.anyio
async def test_create_approval_request_very_high_amount(db_with_data):
    """Test creating approval request with very high amount (district manager level)."""
    employees = db_with_data.get_all(Employee)
    print("EMPLOYEES:", [e.employee_id for e in employees])
    tool = CreateApprovalRequestTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "request_type": "capital_project",
            "requester_id": "EMP-00055555",
            "approver_id": "EMP-00099999",
            "amount": 15000.00
        }
    )

    assert result["status"] == "pending_district_manager"

    approval = db_with_data.get_by_id(ApprovalRequest, result["approval_id"])
    assert approval.status == ApprovalStatus.PENDING_DISTRICT_MANAGER


@pytest.mark.anyio
async def test_create_approval_request_no_amount(db_with_data):
    """Test creating approval request without amount (e.g., time correction)."""
    tool = CreateApprovalRequestTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "request_type": "time_correction",
            "requester_id": "EMP-00077777",
            "approver_id": "EMP-00067890",
        }
    )

    assert result["status"] == "pending_store_manager"

    approval = db_with_data.get_by_id(ApprovalRequest, result["approval_id"])
    assert approval.amount is None


@pytest.mark.anyio
async def test_create_approval_request_without_optional_fields(db_with_data):
    """Test creating approval request with only required fields."""
    tool = CreateApprovalRequestTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "request_type": "priority_upgrade",
            "requester_id": "EMP-00088888",
            "approver_id": "EMP-00067890",

        }
    )

    assert "approval_id" in result
    assert "status" in result

    approval = db_with_data.get_by_id(ApprovalRequest, result["approval_id"])
    assert approval.case_id is None
    assert approval.amount is None


@pytest.mark.anyio
async def test_create_approval_request_unique_ids(db_with_data):
    """Test that multiple approval requests generate unique IDs."""
    tool = CreateApprovalRequestTool()

    result1 = await tool.run_with_validation(
        db_with_data,
        {
            "request_type": "repair_cost",
            "requester_id": "EMP-00012345",
            "approver_id": "EMP-00067890",
            "amount": 500.00
        }
    )

    result2 = await tool.run_with_validation(
        db_with_data,
        {
            "request_type": "repair_cost",
            "requester_id": "EMP-00055555",
            "approver_id": "EMP-00099999",
            "amount": 600.00
        }
    )

    assert result1["approval_id"] != result2["approval_id"]

    # Verify both were created
    approvals = db_with_data.get_all(ApprovalRequest)
    assert len(approvals) >= 7  # 5 initial + 2 new


@pytest.mark.anyio
async def test_create_approval_request_missing_required(db_with_data):
    """Test creating approval request with missing required fields."""
    tool = CreateApprovalRequestTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "request_type": "repair_cost",
                # Missing requester_id and approver_id
            }
        )

    # Should fail validation before reaching the tool
    assert "field required" in str(exc_info.value).lower() or "missing" in str(exc_info.value).lower()
