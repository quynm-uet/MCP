"""Tests for expense_report_submit tool."""

import pytest
from mcp_tools_library.orch_consulting.expense.tools.expense_report_submit import ExpenseReportSubmit
from mcp_tools_library.orch_consulting.expense.tools.expense_report_create import ExpenseReportCreate
from mcp_tools_library.orch_consulting.expense.tools.expense_item_add import ExpenseItemAdd
from mcp_tools_library.orch_consulting.expense.models import ExpenseReport


@pytest.mark.anyio
async def test_expense_report_submit_success(db_with_initial_data):
    """Test successfully submitting a report with items."""
    # First create a report and add an item
    create_tool = ExpenseReportCreate()
    add_item_tool = ExpenseItemAdd()
    submit_tool = ExpenseReportSubmit()
    
    # Create report
    report_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    # Add an item under $75 (no receipt needed)
    await add_item_tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": report_result["report_id"],
            "expense_date": "2025-11-25",
            "amount": 50.00,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    # Submit report
    result = await submit_tool.run_with_validation(
        db_with_initial_data,
        {"report_id": report_result["report_id"]}
    )
    
    assert result["success"] is True
    assert "approver_id" in result
    assert "submitted_date" in result


@pytest.mark.anyio
async def test_expense_report_submit_updates_status(db_with_initial_data):
    """Test that submission updates report status."""
    create_tool = ExpenseReportCreate()
    add_item_tool = ExpenseItemAdd()
    submit_tool = ExpenseReportSubmit()
    
    # Create and add item
    report_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    await add_item_tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": report_result["report_id"],
            "expense_date": "2025-11-25",
            "amount": 50.00,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    # Submit
    await submit_tool.run_with_validation(
        db_with_initial_data,
        {"report_id": report_result["report_id"]}
    )
    
    # Verify status changed
    reports = db_with_initial_data.get_all(ExpenseReport)
    report = next(r for r in reports if r.report_id == report_result["report_id"])
    assert report.status.value == "Submitted"


@pytest.mark.anyio
async def test_expense_report_submit_no_items_fails(db_with_initial_data):
    """Test that submitting report with no items fails."""
    create_tool = ExpenseReportCreate()
    submit_tool = ExpenseReportSubmit()
    
    # Create report without items
    report_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    # Try to submit
    with pytest.raises(Exception) as exc_info:
        await submit_tool.run_with_validation(
            db_with_initial_data,
            {"report_id": report_result["report_id"]}
        )
    
    assert "no expense items" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_report_submit_missing_receipt_fails(db_with_initial_data):
    """Test that submitting with expense > $75 without receipt fails."""
    create_tool = ExpenseReportCreate()
    add_item_tool = ExpenseItemAdd()
    submit_tool = ExpenseReportSubmit()
    
    # Create report
    report_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    # Add item over $75 without receipt
    await add_item_tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": report_result["report_id"],
            "expense_date": "2025-11-25",
            "amount": 150.00,
            "currency": "USD",
            "category": "Technology"
        }
    )
    
    # Try to submit
    with pytest.raises(Exception) as exc_info:
        await submit_tool.run_with_validation(
            db_with_initial_data,
            {"report_id": report_result["report_id"]}
        )
    
    assert "receipt" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_report_submit_with_receipt_succeeds(db_with_initial_data):
    """Test that expense > $75 with receipt can be submitted."""
    create_tool = ExpenseReportCreate()
    add_item_tool = ExpenseItemAdd()
    submit_tool = ExpenseReportSubmit()
    
    # Create report
    report_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    # Add item over $75 WITH receipt
    await add_item_tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": report_result["report_id"],
            "expense_date": "2025-11-25",
            "amount": 150.00,
            "currency": "USD",
            "category": "Technology",
            "receipt_link": "https://receipts.com/receipt.pdf"
        }
    )
    
    # Submit should succeed
    result = await submit_tool.run_with_validation(
        db_with_initial_data,
        {"report_id": report_result["report_id"]}
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_expense_report_submit_not_found(db_with_initial_data):
    """Test submitting non-existent report fails."""
    submit_tool = ExpenseReportSubmit()
    
    with pytest.raises(Exception) as exc_info:
        await submit_tool.run_with_validation(
            db_with_initial_data,
            {"report_id": "EXP-2025-99999"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_report_submit_already_submitted_fails(db_with_initial_data):
    """Test that submitting already submitted report fails."""
    submit_tool = ExpenseReportSubmit()
    
    # EXP-2025-00102 is already Submitted
    with pytest.raises(Exception) as exc_info:
        await submit_tool.run_with_validation(
            db_with_initial_data,
            {"report_id": "EXP-2025-00102"}
        )
    
    assert "draft" in str(exc_info.value).lower() or "status" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_report_submit_sets_approver(db_with_initial_data):
    """Test that submission sets approver."""
    create_tool = ExpenseReportCreate()
    add_item_tool = ExpenseItemAdd()
    submit_tool = ExpenseReportSubmit()
    
    # Create and submit
    report_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    await add_item_tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": report_result["report_id"],
            "expense_date": "2025-11-25",
            "amount": 50.00,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    result = await submit_tool.run_with_validation(
        db_with_initial_data,
        {"report_id": report_result["report_id"]}
    )
    
    # Verify approver is set
    reports = db_with_initial_data.get_all(ExpenseReport)
    report = next(r for r in reports if r.report_id == report_result["report_id"])
    assert report.approver_id == result["approver_id"]
    assert report.approver_id is not None


@pytest.mark.anyio
async def test_expense_report_submit_sets_submitted_date(db_with_initial_data):
    """Test that submission sets submitted date."""
    create_tool = ExpenseReportCreate()
    add_item_tool = ExpenseItemAdd()
    submit_tool = ExpenseReportSubmit()
    
    # Create and submit
    report_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "user_id": "EMP-00999",
            "report_name": "Test Report",
            "project_code": "PRJ-2025-001"
        }
    )
    
    await add_item_tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": report_result["report_id"],
            "expense_date": "2025-11-25",
            "amount": 50.00,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    result = await submit_tool.run_with_validation(
        db_with_initial_data,
        {"report_id": report_result["report_id"]}
    )
    
    # Verify submitted date is set
    reports = db_with_initial_data.get_all(ExpenseReport)
    report = next(r for r in reports if r.report_id == report_result["report_id"])
    assert report.submitted_date == result["submitted_date"]
    assert report.submitted_date is not None
