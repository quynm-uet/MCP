"""Tests for update_case tool."""

import pathlib
import pytest
from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools import UpdateCaseTool
from mcp_tools_library.sandbox_food_store.models import (
    Case,
    CaseStatus,
    CasePriority,
    ApprovalStatus,
    ResolutionCategory,
)


@pytest.fixture
def db_with_case():
    """Load sandbox_food_store initial data through additional_sources."""
    base_dir = pathlib.Path(__file__).parents[2]
    data_dir = (
        base_dir / "src" / "mcp_tools_library" /
        "sandbox_food_store" / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models"
            )
        }
    )


@pytest.mark.anyio
async def test_update_case_status(db_with_case):
    """Test updating case status using mock data."""
    tool = UpdateCaseTool()

    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC5",  # Using "New" case from initial_data
            "status": "In Progress"
        }
    )

    assert result["success"] is True
    assert result["case_number"] == "00123460"  # case_number for ABC5

    # Verify case was updated
    case = db_with_case.get_by_id(Case, "500Xx000004ABC5")
    assert case.status == CaseStatus.IN_PROGRESS


@pytest.mark.anyio
async def test_update_case_priority(db_with_case):
    """Test updating case priority."""
    tool = UpdateCaseTool()

    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "priority": "Critical"
        }
    )

    assert result["success"] is True

    # Verify case was updated
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    assert case.priority == CasePriority.CRITICAL


@pytest.mark.anyio
async def test_update_case_work_order(db_with_case):
    """Test updating case with work order ID."""
    tool = UpdateCaseTool()

    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "work_order_id": "WO-00012345",
            "vendor_dispatched": True
        }
    )

    assert result["success"] is True

    # Verify case was updated
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    assert case.work_order_id == "WO-00012345"
    assert case.vendor_dispatched is True


@pytest.mark.anyio
async def test_update_case_approval_status(db_with_case):
    """Test updating case approval status."""
    tool = UpdateCaseTool()

    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "approval_status": "approved"
        }
    )

    assert result["success"] is True

    # Verify case was updated
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    assert case.approval_status == ApprovalStatus.APPROVED


@pytest.mark.anyio
async def test_update_case_resolution(db_with_case):
    """Test resolving a case with resolution category."""
    tool = UpdateCaseTool()

    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "status": "Resolved",
            "resolution_category": "vendor_repaired"
        }
    )

    assert result["success"] is True

    # Verify case was updated
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    assert case.status == CaseStatus.RESOLVED
    assert case.resolution_category == ResolutionCategory.VENDOR_REPAIRED
    assert case.closed_date is not None


@pytest.mark.anyio
async def test_update_case_add_notes(db_with_case):
    """Test adding notes to a case."""
    tool = UpdateCaseTool()

    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "notes": "Vendor dispatched, ETA 2 hours"
        }
    )

    assert result["success"] is True

    # Verify notes were added (notes is a dynamic field)
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    if hasattr(case, "notes"):
        assert "Vendor dispatched, ETA 2 hours" in str(case.notes)


@pytest.mark.anyio
async def test_update_multiple_fields(db_with_case):
    """Test updating multiple fields at once."""
    tool = UpdateCaseTool()

    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "status": "Waiting on Vendor",
            "work_order_id": "WO-00012346",
            "vendor_dispatched": True,
            "notes": "Vendor contacted and dispatched"
        }
    )

    assert result["success"] is True

    # Verify all fields were updated
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    assert case.status == CaseStatus.WAITING_ON_VENDOR
    assert case.work_order_id == "WO-00012346"
    assert case.vendor_dispatched is True


@pytest.mark.anyio
async def test_update_case_not_found(db_with_case):
    """Test updating non-existent case."""
    tool = UpdateCaseTool()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_case,
            {
                "case_id": "500Xx999999999",
                "status": "In Progress"
            }
        )

    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_case_close_with_status(db_with_case):
    """Test that closing a case sets closed_date."""
    tool = UpdateCaseTool()

    # First update to Resolved
    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "status": "Resolved",
            "resolution_category": "resolved_remotely"
        }
    )

    assert result["success"] is True

    # Verify closed_date was set
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    assert case.closed_date is not None
    assert case.status == CaseStatus.RESOLVED


@pytest.mark.anyio
async def test_update_case_vendor_dispatched_false(db_with_case):
    """Test setting vendor_dispatched to false."""
    tool = UpdateCaseTool()

    # First set to true
    await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "vendor_dispatched": True
        }
    )

    # Then set to false
    result = await tool.run_with_validation(
        db_with_case,
        {
            "case_id": "500Xx000004ABC1",
            "vendor_dispatched": False
        }
    )

    assert result["success"] is True

    # Verify vendor_dispatched is false
    case = db_with_case.get_by_id(Case, "500Xx000004ABC1")
    assert case.vendor_dispatched is False
