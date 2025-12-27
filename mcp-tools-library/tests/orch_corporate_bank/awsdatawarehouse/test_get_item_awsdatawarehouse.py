"""Tests for get_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.awsdatawarehouse.tools.get_item import GetItem


@pytest.mark.anyio
async def test_get_item_by_id_client_performance(db_with_initial_data):
    """Test getting a client performance item by ID."""
    tool = GetItem()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientPerformance", "id": "PERF-00000001"}
    )

    assert "item" in result
    assert result["item"]["performance_id"] == "PERF-00000001"
    assert result["item"]["account_id"] == "ACC-00123"
    assert result["item"]["legal_name"] == "TechCorp Solutions Inc."


@pytest.mark.anyio
async def test_get_item_by_id_client_financials(db_with_initial_data):
    """Test getting a client financials item by ID."""
    tool = GetItem()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientFinancials", "id": "FIN-00000001"}
    )

    assert "item" in result
    assert result["item"]["financial_id"] == "FIN-00000001"
    assert result["item"]["fiscal_year"] == "2024"
    assert result["item"]["line_item"] == "Revenue"


@pytest.mark.anyio
async def test_get_item_by_filter(db_with_initial_data):
    """Test getting item by filter."""
    tool = GetItem()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "filter": {
                "account_id": "ACC-00123",
                "reporting_period": "FY 2025",
                "metric": "Total_Revenue",
                "product": "Total"
            }
        }
    )

    assert "item" in result
    assert result["item"]["performance_id"] == "PERF-00000001"
    assert result["item"]["metric_value"] == "5250000"


@pytest.mark.anyio
async def test_get_item_with_select(db_with_initial_data):
    """Test getting item with field selection."""
    tool = GetItem()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "id": "PERF-00000001",
            "select": ["performance_id", "metric", "metric_value", "metric_unit"]
        }
    )

    assert "item" in result
    assert "performance_id" in result["item"]
    assert "metric" in result["item"]
    assert "metric_value" in result["item"]
    assert "metric_unit" in result["item"]
    # Should not include other fields
    assert "legal_name" not in result["item"]
    assert "reporting_period" not in result["item"]


@pytest.mark.anyio
async def test_get_item_not_found(db_with_initial_data):
    """Test getting non-existent item."""
    tool = GetItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "ClientPerformance", "id": "PERF-99999999"}
        )

    assert "no item found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_item_invalid_table(db_with_initial_data):
    """Test getting item from invalid table."""
    tool = GetItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable", "id": "some-id"}
        )

    assert "unknown table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_item_no_id_or_filter(db_with_initial_data):
    """Test getting item without id or filter."""
    tool = GetItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "ClientPerformance"}
        )

    assert "must be provided" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_item_multiple_matches(db_with_initial_data):
    """Test getting item when multiple matches exist."""
    tool = GetItem()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPerformance",
                "filter": {"account_id": "ACC-00123"}  # Multiple records with this account_id
            }
        )

    assert "multiple items found" in str(exc_info.value).lower()
