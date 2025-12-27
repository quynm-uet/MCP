"""Tests for update_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.awsdatawarehouse.tools.update_item import UpdateItem
from mcp_tools_library.orch_corporate_bank.awsdatawarehouse.tools.get_item import GetItem


@pytest.mark.anyio
async def test_update_item_by_id(db_with_initial_data):
    """Test updating item by ID."""
    tool = UpdateItem()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientFinancials",
            "id": "FIN-00000002",
            "item": {
                "value": "4300",
                "notes": "Updated value per latest restatement"
            }
        }
    )

    assert result["success"] is True


@pytest.mark.anyio
async def test_update_item_by_filter(db_with_initial_data):
    """Test updating item by filter."""
    tool = UpdateItem()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientFinancials",
            "filter": {
                "account_id": "ACC-00123",
                "fiscal_year": "2023",
                "fiscal_period": "Annual",
                "line_item": "Revenue"
            },
            "item": {
                "notes": "Restated per 2024 AR - methodology change",
                "updated_at": "2025-12-07T10:30:00Z"
            }
        }
    )

    assert result["success"] is True


@pytest.mark.anyio
async def test_update_item_persists(db_with_initial_data):
    """Test that update persists in database."""
    update_tool = UpdateItem()
    get_tool = GetItem()

    # Update item
    await update_tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientFinancials",
            "id": "FIN-00000001",
            "item": {
                "value": "5000",
                "notes": "Corrected value"
            }
        }
    )

    # Verify update persisted
    result = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientFinancials", "id": "FIN-00000001"}
    )

    assert result["item"]["value"] == "5000"
    assert result["item"]["notes"] == "Corrected value"


@pytest.mark.anyio
async def test_update_item_not_found_by_id(db_with_initial_data):
    """Test updating non-existent item by ID."""
    tool = UpdateItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientFinancials",
                "id": "FIN-99999999",
                "item": {"value": "1000"}
            }
        )

    assert "no item found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_item_not_found_by_filter(db_with_initial_data):
    """Test updating non-existent item by filter."""
    tool = UpdateItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientFinancials",
                "filter": {"account_id": "ACC-99999"},
                "item": {"value": "1000"}
            }
        )

    assert "no item found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_item_invalid_table(db_with_initial_data):
    """Test updating item in invalid table."""
    tool = UpdateItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "InvalidTable",
                "id": "some-id",
                "item": {"field": "value"}
            }
        )

    assert "unknown table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_item_no_id_or_filter(db_with_initial_data):
    """Test updating without id or filter."""
    tool = UpdateItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientFinancials",
                "item": {"value": "1000"}
            }
        )

    assert "must be provided" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_item_both_id_and_filter(db_with_initial_data):
    """Test updating with both id and filter (should fail)."""
    tool = UpdateItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientFinancials",
                "id": "FIN-00000001",
                "filter": {"account_id": "ACC-00123"},
                "item": {"value": "1000"}
            }
        )

    assert "cannot provide both" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_update_item_partial_fields(db_with_initial_data):
    """Test updating only some fields."""
    update_tool = UpdateItem()
    get_tool = GetItem()

    # Get original item
    original = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientPerformance", "id": "PERF-00000001"}
    )

    # Update only one field
    await update_tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "id": "PERF-00000001",
            "item": {"metric_value": "5500000"}
        }
    )

    # Verify only updated field changed
    updated = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientPerformance", "id": "PERF-00000001"}
    )

    assert updated["item"]["metric_value"] == "5500000"
    assert updated["item"]["legal_name"] == original["item"]["legal_name"]
    assert updated["item"]["reporting_period"] == original["item"]["reporting_period"]
