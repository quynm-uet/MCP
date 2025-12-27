"""Tests for expense_item_add tool."""

import pytest
from mcp_tools_library.orch_consulting.expense.tools.expense_item_add import ExpenseItemAdd
from mcp_tools_library.orch_consulting.expense.models import ExpenseItem


@pytest.mark.anyio
async def test_expense_item_add_success(db_with_initial_data):
    """Test successfully adding an expense item."""
    tool = ExpenseItemAdd()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-25",
            "amount": 125.50,
            "currency": "USD",
            "category": "Meals & Entertainment",
            "receipt_link": "https://northbridge-onedrive.com/receipts/test.pdf"
        }
    )
    
    assert "item_id" in result
    assert result["item_id"].startswith("EXPITEM-2025-")


@pytest.mark.anyio
async def test_expense_item_add_creates_item(db_with_initial_data):
    """Test that item is created in database."""
    tool = ExpenseItemAdd()
    
    initial_count = len(db_with_initial_data.get_all(ExpenseItem))
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-25",
            "amount": 125.50,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    final_count = len(db_with_initial_data.get_all(ExpenseItem))
    assert final_count == initial_count + 1


@pytest.mark.anyio
async def test_expense_item_add_sequential_ids(db_with_initial_data):
    """Test that item IDs are sequential."""
    tool = ExpenseItemAdd()
    
    result1 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-25",
            "amount": 100.00,
            "currency": "USD",
            "category": "Travel - Airfare"
        }
    )
    
    result2 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-26",
            "amount": 50.00,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    # Initial data has 8 items
    assert result1["item_id"] == "EXPITEM-2025-00009"
    assert result2["item_id"] == "EXPITEM-2025-00010"


@pytest.mark.anyio
async def test_expense_item_add_with_receipt(db_with_initial_data):
    """Test adding item with receipt link."""
    tool = ExpenseItemAdd()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-25",
            "amount": 250.00,
            "currency": "USD",
            "category": "Technology",
            "receipt_link": "https://northbridge-onedrive.com/receipts/receipt_001.pdf"
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    created_item = next(i for i in items if i.item_id == result["item_id"])
    
    assert created_item.receipt_link == "https://northbridge-onedrive.com/receipts/receipt_001.pdf"


@pytest.mark.anyio
async def test_expense_item_add_without_receipt(db_with_initial_data):
    """Test adding item without receipt link (for expenses < $75)."""
    tool = ExpenseItemAdd()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-25",
            "amount": 50.00,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    items = db_with_initial_data.get_all(ExpenseItem)
    created_item = next(i for i in items if i.item_id == result["item_id"])
    
    assert created_item.receipt_link is None


@pytest.mark.anyio
async def test_expense_item_add_invalid_report(db_with_initial_data):
    """Test adding item to non-existent report fails."""
    tool = ExpenseItemAdd()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "report_id": "EXP-2025-99999",
                "expense_date": "2025-11-25",
                "amount": 100.00,
                "currency": "USD",
                "category": "Meals & Entertainment"
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_expense_item_add_different_categories(db_with_initial_data):
    """Test adding items with different expense categories."""
    tool = ExpenseItemAdd()
    
    categories = [
        "Travel - Airfare",
        "Travel - Hotel",
        "Travel - Ground Transportation",
        "Office Supplies"
    ]
    
    for category in categories:
        result = await tool.run_with_validation(
            db_with_initial_data,
            {
                "report_id": "EXP-2025-00101",
                "expense_date": "2025-11-25",
                "amount": 100.00,
                "currency": "USD",
                "category": category
            }
        )
        
        assert result["item_id"] is not None


@pytest.mark.anyio
async def test_expense_item_add_multiple_items_same_report(db_with_initial_data):
    """Test adding multiple items to same report."""
    tool = ExpenseItemAdd()
    
    result1 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-25",
            "amount": 100.00,
            "currency": "USD",
            "category": "Meals & Entertainment"
        }
    )
    
    result2 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "report_id": "EXP-2025-00101",
            "expense_date": "2025-11-26",
            "amount": 200.00,
            "currency": "USD",
            "category": "Travel - Hotel"
        }
    )
    
    assert result1["item_id"] != result2["item_id"]
    
    # Verify both items are linked to same report
    items = db_with_initial_data.get_all(ExpenseItem)
    item1 = next(i for i in items if i.item_id == result1["item_id"])
    item2 = next(i for i in items if i.item_id == result2["item_id"])
    
    assert item1.report_id == "EXP-2025-00101"
    assert item2.report_id == "EXP-2025-00101"


@pytest.mark.anyio
async def test_expense_item_add_different_currencies(db_with_initial_data):
    """Test adding items with different currencies."""
    tool = ExpenseItemAdd()
    
    currencies = ["USD", "EUR", "GBP"]
    
    for currency in currencies:
        result = await tool.run_with_validation(
            db_with_initial_data,
            {
                "report_id": "EXP-2025-00101",
                "expense_date": "2025-11-25",
                "amount": 100.00,
                "currency": currency,
                "category": "Meals & Entertainment"
            }
        )
        
        items = db_with_initial_data.get_all(ExpenseItem)
        created_item = next(i for i in items if i.item_id == result["item_id"])
        assert created_item.currency == currency
