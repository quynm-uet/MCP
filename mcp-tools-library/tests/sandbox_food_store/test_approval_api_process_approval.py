"""Tests for process_approval tool."""

import pathlib
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import ProcessApprovalTool
from mcp_tools_library.sandbox_food_store.models import (
    ApprovalRequest,
    ApprovalStatus,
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
async def test_process_approval_approve_success(db_with_data):
    """Test approving a pending approval request."""
    tool = ProcessApprovalTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "approval_id": "APR-00012345",
            "approver_id": "EMP-00067890",
            "decision": "approved",
            "comments": "Approved - within budget and necessary for operations"
        }
    )

    assert result["success"] is True
    assert result["new_status"] == "approved"
    assert result["case_id"] == "500Xx000001GHI1"

    # Verify approval was updated in database
    approval = db_with_data.get_by_id(ApprovalRequest, "APR-00012345")
    assert approval.status == ApprovalStatus.APPROVED
    assert approval.decision_date is not None


@pytest.mark.anyio
async def test_process_approval_deny_success(db_with_data):
    """Test denying a pending approval request."""
    tool = ProcessApprovalTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "approval_id": "APR-00012346",
            "approver_id": "EMP-00067891",
            "decision": "denied",
            "comments": "Cost too high, need alternative solution"
        }
    )

    assert result["success"] is True
    assert result["new_status"] == "denied"
    assert result["case_id"] == "500Xx000001GHI2"

    # Verify approval was updated
    approval = db_with_data.get_by_id(ApprovalRequest, "APR-00012346")
    assert approval.status == ApprovalStatus.DENIED
    assert approval.decision_date is not None


@pytest.mark.anyio
async def test_process_approval_without_comments(db_with_data):
    """Test processing approval without optional comments."""
    tool = ProcessApprovalTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "approval_id": "APR-00012349",
            "approver_id": "EMP-00067890",
            "decision": "approved"
        }
    )

    assert result["success"] is True
    assert result["new_status"] == "approved"
    # case_id can be None or not present in result when approval has no linked case
    assert result.get("case_id") is None


@pytest.mark.anyio
async def test_process_approval_not_found(db_with_data):
    """Test processing non-existent approval request."""
    tool = ProcessApprovalTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "approval_id": "APR-99999999",
                "approver_id": "EMP-00067890",
                "decision": "approved"
            }
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_process_approval_wrong_approver(db_with_data):
    """Test processing approval with wrong approver."""
    tool = ProcessApprovalTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "approval_id": "APR-00012345",
                "approver_id": "EMP-99999999",
                "decision": "approved"
            }
        )

    assert "authority" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_process_approval_invalid_decision(db_with_data):
    """Test processing approval with invalid decision value."""
    tool = ProcessApprovalTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_data,
            {
                "approval_id": "APR-00012345",
                "approver_id": "EMP-00067890",
                "decision": "maybe"
            }
        )

    assert "invalid decision" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_process_approval_already_processed(db_with_data):
    """Test that already approved requests still update successfully."""
    tool = ProcessApprovalTool()

    # Try to process already approved request (APR-00012347 is already approved)
    result = await tool.run_with_validation(
        db_with_data,
        {
            "approval_id": "APR-00012347",
            "approver_id": "EMP-00067890",
            "decision": "approved"
        }
    )

    assert result["success"] is True
    assert result["new_status"] == "approved"


@pytest.mark.anyio
async def test_process_approval_district_manager_level(db_with_data):
    """Test processing district manager level approval."""
    tool = ProcessApprovalTool()

    result = await tool.run_with_validation(
        db_with_data,
        {
            "approval_id": "APR-00012346",
            "approver_id": "EMP-00067891",
            "decision": "approved",
            "comments": "Approved for immediate replacement"
        }
    )

    assert result["success"] is True
    assert result["new_status"] == "approved"

    # Verify original status was pending_district_manager
    approval = db_with_data.get_by_id(ApprovalRequest, "APR-00012346")
    assert approval.status == ApprovalStatus.APPROVED
