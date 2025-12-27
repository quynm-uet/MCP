"""Tests for get_items tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.awsdatawarehouse.tools.get_items import GetItems


@pytest.mark.anyio
async def test_get_items_all_client_performance(db_with_initial_data):
    """Test getting all client performance items."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientPerformance"}
    )

    assert "items" in result
    assert len(result["items"]) > 0
    assert all("performance_id" in item for item in result["items"])


@pytest.mark.anyio
async def test_get_items_with_filter_account(db_with_initial_data):
    """Test filtering items by account_id."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "filter": {"account_id": "ACC-00123"}
        }
    )

    assert len(result["items"]) > 0
    assert all(item["account_id"] == "ACC-00123" for item in result["items"])


@pytest.mark.anyio
async def test_get_items_with_filter_list(db_with_initial_data):
    """Test filtering items with list of values."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "filter": {
                "account_id": ["ACC-00123", "ACC-00456"]
            }
        }
    )

    assert len(result["items"]) > 0
    assert all(item["account_id"] in ["ACC-00123", "ACC-00456"] for item in result["items"])


@pytest.mark.anyio
async def test_get_items_with_select(db_with_initial_data):
    """Test getting items with field selection."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "select": ["account_id", "metric", "metric_value"]
        }
    )

    assert len(result["items"]) > 0
    # Should include performance_id (primary key) even if not in select
    assert all("performance_id" in item for item in result["items"])
    assert all("account_id" in item for item in result["items"])
    assert all("metric" in item for item in result["items"])
    # Should not include other fields
    assert all("legal_name" not in item for item in result["items"])


@pytest.mark.anyio
async def test_get_items_with_orderby_asc(db_with_initial_data):
    """Test getting items with ascending order."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "filter": {"account_id": "ACC-00123"},
            "orderby": "metric_value asc"
        }
    )

    assert len(result["items"]) > 1
    # Verify ascending order
    values = [int(item["metric_value"]) for item in result["items"]]
    assert values == sorted(values)


@pytest.mark.anyio
async def test_get_items_with_orderby_desc(db_with_initial_data):
    """Test getting items with descending order."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "filter": {"account_id": "ACC-00123"},
            "orderby": "metric_value desc"
        }
    )

    assert len(result["items"]) > 1
    # Verify descending order
    values = [int(item["metric_value"]) for item in result["items"]]
    assert values == sorted(values, reverse=True)


@pytest.mark.anyio
async def test_get_items_with_top_limit(db_with_initial_data):
    """Test limiting results with top parameter."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientPerformance", "top": 2}
    )

    assert len(result["items"]) <= 2


@pytest.mark.anyio
async def test_get_items_max_top_limit(db_with_initial_data):
    """Test that top is limited to 1000."""
    tool = GetItems()

    # Test with valid top (should work)
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "ClientPerformance", "top": 1000}
    )
    assert len(result["items"]) <= 1000
    
    # Test with invalid top (should fail validation)
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "ClientPerformance", "top": 2000}
        )
    assert "less than or equal to 1000" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_items_empty_result(db_with_initial_data):
    """Test getting items with no matches."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "filter": {"account_id": "ACC-99999"}
        }
    )

    assert result["items"] == []


@pytest.mark.anyio
async def test_get_items_invalid_table(db_with_initial_data):
    """Test getting items from invalid table."""
    tool = GetItems()

    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable"}
        )

    assert "unknown table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_get_items_combined_filters(db_with_initial_data):
    """Test getting items with combined filters."""
    tool = GetItems()

    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "ClientPerformance",
            "filter": {
                "account_id": "ACC-00123",
                "reporting_period": "FY 2025",
                "product": "Total"
            },
            "select": ["metric", "metric_value"],
            "orderby": "metric_value desc",
            "top": 5
        }
    )

    assert len(result["items"]) > 0
    assert all(item.get("account_id") is None or "performance_id" in item for item in result["items"])
