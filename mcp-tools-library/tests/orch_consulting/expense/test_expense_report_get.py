"""Tests for expense_report_get tool."""

import pytest
from mcp_tools_library.orch_consulting.expense.tools.expense_report_get import ExpenseReportGet


@pytest.mark.anyio
async def test_expense_report_get_success(db_with_initial_data):
    """Test successfully retrieving an expense report."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00101"}
    )
    
    assert result["report_id"] == "EXP-2025-00101"
    assert result["employee_id"] == "EMP-00123"
    assert result["report_name"] == "Client Meeting Travel - November 2025"


@pytest.mark.anyio
async def test_expense_report_get_draft_status(db_with_initial_data):
    """Test retrieving a Draft report."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00101"}
    )
    
    assert result["status"] == "Draft"
    assert result.get("approver_id") is None
    assert result.get("submitted_date") is None


@pytest.mark.anyio
async def test_expense_report_get_submitted_status(db_with_initial_data):
    """Test retrieving a Submitted report with approver."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00102"}
    )
    
    assert result["status"] == "Submitted"
    assert result["approver_id"] == "EMP-00789"
    assert result["submitted_date"] == "2025-11-20"


@pytest.mark.anyio
async def test_expense_report_get_approved_status(db_with_initial_data):
    """Test retrieving an Approved report."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00103"}
    )
    
    assert result["status"] == "Approved"
    assert result["approver_id"] == "EMP-00789"


@pytest.mark.anyio
async def test_expense_report_get_paid_status(db_with_initial_data):
    """Test retrieving a Paid report."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00104"}
    )
    
    assert result["status"] == "Paid"


@pytest.mark.anyio
async def test_expense_report_get_rejected_status(db_with_initial_data):
    """Test retrieving a Rejected report."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00105"}
    )
    
    assert result["status"] == "Rejected"


@pytest.mark.anyio
async def test_expense_report_get_not_found(db_with_initial_data):
    """Test retrieving non-existent report fails."""
    tool = ExpenseReportGet()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"report_id": "EXP-2025-99999"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_report_get_project_code(db_with_initial_data):
    """Test that project code is returned correctly."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00102"}
    )
    
    assert result["project_code"] == "PRJ-2025-002"


@pytest.mark.anyio
async def test_expense_report_get_all_fields(db_with_initial_data):
    """Test that all fields are returned correctly."""
    tool = ExpenseReportGet()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"report_id": "EXP-2025-00102"}
    )
    
    # Verify all expected fields are present
    assert "report_id" in result
    assert "employee_id" in result
    assert "report_name" in result
    assert "project_code" in result
    assert "status" in result
    assert "approver_id" in result
    assert "submitted_date" in result
