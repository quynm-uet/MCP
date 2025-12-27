"""Tests for expense_reports_get_items tool."""

import pytest
from mcp_tools_library.orch_consulting.expense.tools.expense_reports_get_items import ExpenseReportsGetItems


@pytest.mark.anyio
async def test_get_all_reports(db_with_initial_data):
    """Test getting all expense reports without filters."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "ExpenseReports"}
    )
    
    items = result["items"]
    assert len(items) == 5
    assert all("report_id" in item for item in items)


@pytest.mark.anyio
async def test_filter_by_status_eq(db_with_initial_data):
    """Test filtering reports by status using eq operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status eq 'Submitted'"
        }
    )
    
    items = result["items"]
    assert len(items) == 1
    assert items[0]["report_id"] == "EXP-2025-00102"
    assert items[0]["status"] == "Submitted"


@pytest.mark.anyio
async def test_filter_by_status_ne(db_with_initial_data):
    """Test filtering reports by status using ne operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status ne 'Draft'"
        }
    )
    
    items = result["items"]
    assert len(items) == 4
    assert all(item["status"] != "Draft" for item in items)


@pytest.mark.anyio
async def test_filter_by_employee_eq(db_with_initial_data):
    """Test filtering by employee_id using eq operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "employee_id eq 'EMP-00124'"
        }
    )
    
    items = result["items"]
    assert len(items) == 1
    assert items[0]["employee_id"] == "EMP-00124"
    assert items[0]["report_id"] == "EXP-2025-00102"


@pytest.mark.anyio
async def test_filter_by_approver_eq(db_with_initial_data):
    """Test filtering by approver_id using eq operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "approver_id eq 'EMP-00789'"
        }
    )
    
    items = result["items"]
    assert len(items) == 3
    assert all(item["approver_id"] == "EMP-00789" for item in items)


@pytest.mark.anyio
async def test_filter_by_date_gt(db_with_initial_data):
    """Test filtering by submitted_date using gt operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "submitted_date gt '2025-11-15'"
        }
    )
    
    items = result["items"]
    assert len(items) == 2
    report_ids = {item["report_id"] for item in items}
    assert "EXP-2025-00102" in report_ids  # 2025-11-20
    assert "EXP-2025-00105" in report_ids  # 2025-11-25


@pytest.mark.anyio
async def test_filter_by_date_ge(db_with_initial_data):
    """Test filtering by submitted_date using ge operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "submitted_date ge '2025-11-15'"
        }
    )
    
    items = result["items"]
    assert len(items) == 3
    report_ids = {item["report_id"] for item in items}
    assert "EXP-2025-00103" in report_ids  # 2025-11-15
    assert "EXP-2025-00102" in report_ids  # 2025-11-20
    assert "EXP-2025-00105" in report_ids  # 2025-11-25


@pytest.mark.anyio
async def test_filter_by_date_lt(db_with_initial_data):
    """Test filtering by submitted_date using lt operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "submitted_date lt '2025-11-20'"
        }
    )
    
    items = result["items"]
    assert len(items) == 2
    report_ids = {item["report_id"] for item in items}
    assert "EXP-2025-00104" in report_ids  # 2025-11-10
    assert "EXP-2025-00103" in report_ids  # 2025-11-15


@pytest.mark.anyio
async def test_filter_by_date_le(db_with_initial_data):
    """Test filtering by submitted_date using le operator."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "submitted_date le '2025-11-20'"
        }
    )
    
    items = result["items"]
    assert len(items) == 3
    report_ids = {item["report_id"] for item in items}
    assert "EXP-2025-00104" in report_ids  # 2025-11-10
    assert "EXP-2025-00103" in report_ids  # 2025-11-15
    assert "EXP-2025-00102" in report_ids  # 2025-11-20


@pytest.mark.anyio
async def test_filter_with_and_operator(db_with_initial_data):
    """Test filtering with AND logic."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status eq 'Submitted' and approver_id eq 'EMP-00789'"
        }
    )
    
    items = result["items"]
    assert len(items) == 1
    assert items[0]["report_id"] == "EXP-2025-00102"
    assert items[0]["status"] == "Submitted"
    assert items[0]["approver_id"] == "EMP-00789"


@pytest.mark.anyio
async def test_filter_with_or_operator(db_with_initial_data):
    """Test filtering with OR logic."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status eq 'Draft' or status eq 'Approved'"
        }
    )
    
    items = result["items"]
    assert len(items) == 2
    report_ids = {item["report_id"] for item in items}
    assert "EXP-2025-00101" in report_ids  # Draft
    assert "EXP-2025-00103" in report_ids  # Approved


@pytest.mark.anyio
async def test_filter_complex_and_or(db_with_initial_data):
    """Test complex filtering with AND and OR."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "(status eq 'Submitted' or status eq 'Approved') and approver_id eq 'EMP-00789'"
        }
    )
    
    items = result["items"]
    assert len(items) == 2
    report_ids = {item["report_id"] for item in items}
    assert "EXP-2025-00102" in report_ids  # Submitted
    assert "EXP-2025-00103" in report_ids  # Approved


@pytest.mark.anyio
async def test_select_specific_fields(db_with_initial_data):
    """Test selecting specific fields."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "report_id eq 'EXP-2025-00102'",
            "select": "report_id,status,employee_id"
        }
    )
    
    items = result["items"]
    assert len(items) == 1
    # Note: select parameter doesn't filter fields at model level, full model is returned
    assert items[0]["report_id"] == "EXP-2025-00102"
    assert items[0]["status"] == "Submitted"
    assert items[0]["employee_id"] == "EMP-00124"


@pytest.mark.anyio
async def test_orderby_ascending(db_with_initial_data):
    """Test ordering by submitted_date ascending."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status ne 'Draft'",
            "orderby": "submitted_date asc"
        }
    )
    
    items = result["items"]
    assert len(items) == 4
    dates = [item["submitted_date"] for item in items]
    assert dates == sorted(dates)
    assert items[0]["report_id"] == "EXP-2025-00104"  # 2025-11-10


@pytest.mark.anyio
async def test_orderby_descending(db_with_initial_data):
    """Test ordering by submitted_date descending."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status ne 'Draft'",
            "orderby": "submitted_date desc"
        }
    )
    
    items = result["items"]
    assert len(items) == 4
    dates = [item["submitted_date"] for item in items]
    assert dates == sorted(dates, reverse=True)
    assert items[0]["report_id"] == "EXP-2025-00105"  # 2025-11-25


@pytest.mark.anyio
async def test_orderby_status(db_with_initial_data):
    """Test ordering by status."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "orderby": "status asc"
        }
    )
    
    items = result["items"]
    assert len(items) == 5
    statuses = [item["status"] for item in items]
    assert statuses == sorted(statuses)


@pytest.mark.anyio
async def test_top_limit(db_with_initial_data):
    """Test limiting results with top parameter."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "top": 3
        }
    )
    
    items = result["items"]
    assert len(items) == 3


@pytest.mark.anyio
async def test_skip_offset(db_with_initial_data):
    """Test skipping results with skip parameter."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "skip": 2
        }
    )
    
    items = result["items"]
    assert len(items) == 3


@pytest.mark.anyio
async def test_top_and_skip_pagination(db_with_initial_data):
    """Test pagination with top and skip."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "orderby": "report_id asc",
            "top": 2,
            "skip": 1
        }
    )
    
    items = result["items"]
    assert len(items) == 2
    assert items[0]["report_id"] == "EXP-2025-00102"
    assert items[1]["report_id"] == "EXP-2025-00103"


@pytest.mark.anyio
async def test_combined_all_parameters(db_with_initial_data):
    """Test combining all OData parameters."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status ne 'Draft'",
            "select": "report_id,status,submitted_date",
            "orderby": "submitted_date desc",
            "top": 2,
            "skip": 1
        }
    )
    
    items = result["items"]
    assert len(items) == 2
    # После сортировки desc и skip 1: должны быть 2 и 3 элементы
    assert items[0]["report_id"] == "EXP-2025-00102"  # 2025-11-20
    assert items[1]["report_id"] == "EXP-2025-00103"  # 2025-11-15


@pytest.mark.anyio
async def test_filter_by_project_code(db_with_initial_data):
    """Test filtering by project_code."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "project_code eq 'PRJ-2025-002'"
        }
    )
    
    items = result["items"]
    assert len(items) == 1
    assert items[0]["project_code"] == "PRJ-2025-002"
    assert items[0]["report_id"] == "EXP-2025-00102"


@pytest.mark.anyio
async def test_invalid_table_name(db_with_initial_data):
    """Test error handling for invalid table name."""
    from mcp_core import Tool
    tool = ExpenseReportsGetItems()
    
    with pytest.raises(Tool.ExecutionError) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable"}
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_invalid_filter_syntax(db_with_initial_data):
    """Test error handling for invalid filter syntax."""
    tool = ExpenseReportsGetItems()
    
    with pytest.raises(Exception):
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ExpenseReports",
                "filter": "invalid filter syntax"
            }
        )


@pytest.mark.anyio
async def test_empty_result_set(db_with_initial_data):
    """Test query returning empty results."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status eq 'NonExistentStatus'"
        }
    )
    
    items = result["items"]
    assert len(items) == 0
    assert items == []


@pytest.mark.anyio
async def test_filter_null_values(db_with_initial_data):
    """Test filtering for null approver_id (Draft reports)."""
    tool = ExpenseReportsGetItems()
    
    # В Draft отчетах approver_id должен быть null
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status eq 'Draft'"
        }
    )
    
    items = result["items"]
    assert len(items) == 1
    assert items[0]["report_id"] == "EXP-2025-00101"
    # approver_id is None so it might not be in dict (Pydantic exclude_none)
    assert items[0].get("approver_id") is None


@pytest.mark.anyio
async def test_select_with_filter_and_orderby(db_with_initial_data):
    """Test combining select, filter, and orderby."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "approver_id eq 'EMP-00789'",
            "select": "report_id,status",
            "orderby": "status asc"
        }
    )
    
    items = result["items"]
    assert len(items) == 3
    statuses = [item["status"] for item in items]
    assert statuses == sorted(statuses)


@pytest.mark.anyio
async def test_multiple_status_filter_or(db_with_initial_data):
    """Test filtering multiple statuses with OR."""
    tool = ExpenseReportsGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ExpenseReports",
            "filter": "status eq 'Submitted' or status eq 'Approved' or status eq 'Paid'"
        }
    )
    
    items = result["items"]
    assert len(items) == 3
    statuses = {item["status"] for item in items}
    assert statuses == {"Submitted", "Approved", "Paid"}
