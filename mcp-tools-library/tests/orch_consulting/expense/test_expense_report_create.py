"""Tests for expense_report_create tool."""

import pytest
from mcp_tools_library.orch_consulting.expense.tools.expense_report_create import ExpenseReportCreate
from mcp_tools_library.orch_consulting.expense.models import ExpenseReport, ReportStatus


@pytest.mark.anyio
async def test_expense_report_create_success(db_with_initial_data):
    """Test successfully creating an expense report."""
    tool = ExpenseReportCreate()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report - December 2025",
            "project_code": "PRJ-2025-999"
        }
    )
    
    assert "report_id" in result
    assert result["report_id"].startswith("EXP-2025-")


@pytest.mark.anyio
async def test_expense_report_create_draft_status(db_with_initial_data):
    """Test that new report is created in Draft status."""
    tool = ExpenseReportCreate()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    # Verify report was created with Draft status
    reports = db_with_initial_data.get_all(ExpenseReport)
    created_report = None
    for r in reports:
        if r.report_id == result["report_id"]:
            created_report = r
            break
    
    assert created_report is not None
    assert created_report.status == ReportStatus.DRAFT


@pytest.mark.anyio
async def test_expense_report_create_sequential_ids(db_with_initial_data):
    """Test that report IDs are sequential."""
    tool = ExpenseReportCreate()
    
    result1 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "First Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    result2 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Second Report",
            "project_code": "PRJ-2025-002"
        }
    )
    
    # Initial data has 5 reports, so next IDs are 6 and 7
    assert result1["report_id"] == "EXP-2025-00006"
    assert result2["report_id"] == "EXP-2025-00007"


@pytest.mark.anyio
async def test_expense_report_create_stores_all_fields(db_with_initial_data):
    """Test that all input fields are stored correctly."""
    tool = ExpenseReportCreate()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00888",
            "report_name": "Detailed Test Report",
            "project_code": "PRJ-2025-777"
        }
    )
    
    reports = db_with_initial_data.get_all(ExpenseReport)
    created_report = None
    for r in reports:
        if r.report_id == result["report_id"]:
            created_report = r
            break
    
    assert created_report.employee_id == "EMP-00888"
    assert created_report.report_name == "Detailed Test Report"
    assert created_report.project_code == "PRJ-2025-777"


@pytest.mark.anyio
async def test_expense_report_create_no_approver(db_with_initial_data):
    """Test that Draft reports have no approver assigned."""
    tool = ExpenseReportCreate()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    reports = db_with_initial_data.get_all(ExpenseReport)
    created_report = None
    for r in reports:
        if r.report_id == result["report_id"]:
            created_report = r
            break
    
    assert created_report.approver_id is None
    assert created_report.submitted_date is None


@pytest.mark.anyio
async def test_expense_report_create_persists(db_with_initial_data):
    """Test that created report persists in database."""
    tool = ExpenseReportCreate()
    
    initial_count = len(db_with_initial_data.get_all(ExpenseReport))
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Persistence Test",
            "project_code": "PRJ-2025-001"
        }
    )
    
    final_count = len(db_with_initial_data.get_all(ExpenseReport))
    assert final_count == initial_count + 1
    
    # Verify the specific report exists
    reports = db_with_initial_data.get_all(ExpenseReport)
    report_ids = [r.report_id for r in reports]
    assert result["report_id"] in report_ids


@pytest.mark.anyio
async def test_expense_report_create_multiple_reports_same_user(db_with_initial_data):
    """Test that same user can create multiple reports."""
    tool = ExpenseReportCreate()
    
    result1 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "First Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    result2 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Second Report",
            "project_code": "PRJ-2025-002"
        }
    )
    
    assert result1["report_id"] != result2["report_id"]
    
    reports = db_with_initial_data.get_all(ExpenseReport)
    user_reports = [r for r in reports if r.employee_id == "EMP-00999"]
    assert len(user_reports) == 2


@pytest.mark.anyio
async def test_expense_report_create_different_projects(db_with_initial_data):
    """Test creating reports for different projects."""
    tool = ExpenseReportCreate()
    
    result1 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Project A Expenses",
            "project_code": "PRJ-2025-AAA"
        }
    )
    
    result2 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Project B Expenses",
            "project_code": "PRJ-2025-BBB"
        }
    )
    
    reports = db_with_initial_data.get_all(ExpenseReport)
    report1 = next(r for r in reports if r.report_id == result1["report_id"])
    report2 = next(r for r in reports if r.report_id == result2["report_id"])
    
    assert report1.project_code == "PRJ-2025-AAA"
    assert report2.project_code == "PRJ-2025-BBB"
