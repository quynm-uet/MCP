"""Tests for expense_item_update tool."""

import pytest
from mcp_tools_library.orch_consulting.expense.tools.expense_item_update import ExpenseItemUpdate
from mcp_tools_library.orch_consulting.expense.models import ExpenseItem


@pytest.mark.anyio
async def test_expense_item_update_success(db_with_initial_data):
    """Test successfully updating an expense item."""
    tool = ExpenseItemUpdate()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {"project_code": "PRJ-2025-999"}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_expense_item_update_project_code(db_with_initial_data):
    """Test updating project code."""
    tool = ExpenseItemUpdate()
    
    await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {"project_code": "PRJ-2025-NEW"}
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    updated_item = next(i for i in items if i.item_id == "EXPITEM-2025-00201")
    assert updated_item.project_code == "PRJ-2025-NEW"


@pytest.mark.anyio
async def test_expense_item_update_allocation_percent(db_with_initial_data):
    """Test updating project allocation percentage."""
    tool = ExpenseItemUpdate()
    
    await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {"project_allocation_percent": 75}
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    updated_item = next(i for i in items if i.item_id == "EXPITEM-2025-00201")
    assert updated_item.project_allocation_percent == 75


@pytest.mark.anyio
async def test_expense_item_update_multiple_fields(db_with_initial_data):
    """Test updating multiple fields at once."""
    tool = ExpenseItemUpdate()
    
    await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {
                "project_code": "PRJ-2025-777",
                "project_allocation_percent": 50,
                "receipt_link": "https://new-link.com/receipt.pdf"
            }
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    updated_item = next(i for i in items if i.item_id == "EXPITEM-2025-00201")
    
    assert updated_item.project_code == "PRJ-2025-777"
    assert updated_item.project_allocation_percent == 50
    assert updated_item.receipt_link == "https://new-link.com/receipt.pdf"


@pytest.mark.anyio
async def test_expense_item_update_amount(db_with_initial_data):
    """Test updating expense amount."""
    tool = ExpenseItemUpdate()
    
    await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {"amount": 500.75}
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    updated_item = next(i for i in items if i.item_id == "EXPITEM-2025-00201")
    assert updated_item.amount == 500.75


@pytest.mark.anyio
async def test_expense_item_update_category(db_with_initial_data):
    """Test updating expense category."""
    tool = ExpenseItemUpdate()
    
    await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {"category": "Technology"}
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    updated_item = next(i for i in items if i.item_id == "EXPITEM-2025-00201")
    assert updated_item.category.value == "Technology"


@pytest.mark.anyio
async def test_expense_item_update_receipt_link(db_with_initial_data):
    """Test updating receipt link."""
    tool = ExpenseItemUpdate()
    
    await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {"receipt_link": "https://updated-receipt.com/new.pdf"}
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    updated_item = next(i for i in items if i.item_id == "EXPITEM-2025-00201")
    assert updated_item.receipt_link == "https://updated-receipt.com/new.pdf"


@pytest.mark.anyio
async def test_expense_item_update_not_found(db_with_initial_data):
    """Test updating non-existent item fails."""
    tool = ExpenseItemUpdate()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "item_id": "EXPITEM-2025-99999",
                "fields": {"amount": 100.00}
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_item_update_approved_report_fails(db_with_initial_data):
    """Test that updating items in Approved reports fails."""
    tool = ExpenseItemUpdate()
    
    # EXPITEM-2025-00204 belongs to EXP-2025-00103 which is Approved
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "item_id": "EXPITEM-2025-00204",
                "fields": {"amount": 100.00}
            }
        )
    
    assert "cannot update" in str(exc_info.value).lower() or "approved" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_item_update_paid_report_fails(db_with_initial_data):
    """Test that updating items in Paid reports fails."""
    tool = ExpenseItemUpdate()
    
    # EXPITEM-2025-00206 belongs to EXP-2025-00104 which is Paid
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "item_id": "EXPITEM-2025-00206",
                "fields": {"amount": 100.00}
            }
        )
    
    assert "cannot update" in str(exc_info.value).lower() or "paid" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_item_update_persists(db_with_initial_data):
    """Test that updates persist in database."""
    tool = ExpenseItemUpdate()
    
    # First update
    await tool.run_with_validation(
        db_with_initial_data,
        {
            "item_id": "EXPITEM-2025-00201",
            "fields": {"amount": 999.99}
        }
    )
    
    # Verify persistence by retrieving again
    items = db_with_initial_data.get_all(ExpenseItem)
    updated_item = next(i for i in items if i.item_id == "EXPITEM-2025-00201")
    assert updated_item.amount == 999.99
