"""Tests for get_pending_approvals tool."""

import pathlib
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import GetPendingApprovalsTool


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
async def test_get_pending_approvals_with_results(db_with_data):
    """Test retrieving pending approvals for approver with pending items."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-00067890"}
    )

    assert "pending_approvals" in result
    pending = result["pending_approvals"]

    # EMP-00067890 has APR-00012345 and APR-00012349 pending
    assert len(pending) >= 2

    # Verify they are all pending
    for approval in pending:
        assert "pending" in approval["status"]
        assert approval["approver_employee_id"] == "EMP-00067890"


@pytest.mark.anyio
async def test_get_pending_approvals_ordered_by_date(db_with_data):
    """Test that pending approvals are ordered by created_date ASC."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-00067890"}
    )

    pending = result["pending_approvals"]

    if len(pending) > 1:
        # Verify ordering
        for i in range(len(pending) - 1):
            created_date_1 = pending[i]["created_date"]
            created_date_2 = pending[i + 1]["created_date"]
            assert created_date_1 <= created_date_2


@pytest.mark.anyio
async def test_get_pending_approvals_excludes_processed(db_with_data):
    """Test that processed approvals are not included."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-00067890"}
    )

    pending = result["pending_approvals"]

    # APR-00012347 is approved by EMP-00067890 - should not be in list
    approval_ids = [a["id"] for a in pending]
    assert "APR-00012347" not in approval_ids


@pytest.mark.anyio
async def test_get_pending_approvals_different_approver(db_with_data):
    """Test retrieving pending approvals for different approver."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-00067891"}
    )

    pending = result["pending_approvals"]

    # EMP-00067891 has APR-00012346 pending
    assert len(pending) >= 1

    for approval in pending:
        assert approval["approver_employee_id"] == "EMP-00067891"


@pytest.mark.anyio
async def test_get_pending_approvals_no_results(db_with_data):
    """Test retrieving pending approvals for approver with no pending items."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-99999999"}
    )

    assert "pending_approvals" in result
    assert result["pending_approvals"] == []


@pytest.mark.anyio
async def test_get_pending_approvals_pending_store_manager(db_with_data):
    """Test retrieving approvals with pending_store_manager status."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-00067890"}
    )

    pending = result["pending_approvals"]

    # Find APR-00012345 which is pending_store_manager
    apr_12345 = [a for a in pending if a["id"] == "APR-00012345"]
    assert len(apr_12345) == 1
    assert apr_12345[0]["status"] == "pending_store_manager"


@pytest.mark.anyio
async def test_get_pending_approvals_pending_district_manager(db_with_data):
    """Test retrieving approvals with pending_district_manager status."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-00067891"}
    )

    pending = result["pending_approvals"]

    # Find APR-00012346 which is pending_district_manager
    apr_12346 = [a for a in pending if a["id"] == "APR-00012346"]
    assert len(apr_12346) == 1
    assert apr_12346[0]["status"] == "pending_district_manager"


@pytest.mark.anyio
async def test_get_pending_approvals_includes_all_fields(db_with_data):
    """Test that returned approvals include all necessary fields."""
    tool = GetPendingApprovalsTool()

    result = await tool.run_with_validation(
        db_with_data,
        {"approver_id": "EMP-00067890"}
    )

    pending = result["pending_approvals"]

    if len(pending) > 0:
        approval = pending[0]

        # Verify key fields are present
        expected_fields = [
            "id", "request_type", "requester_employee_id", "approver_employee_id",
            "status", "created_date"
        ]

        for field in expected_fields:
            assert field in approval, f"Field {field} missing from approval record"
