"""Tests for jira_get_items tool with OData support."""

import pytest
from mcp_tools_library.orch_consulting.jira.tools.get_items import JiraGetItems


@pytest.mark.anyio
async def test_jira_get_items_all_tickets(db_with_initial_data):
    """Test getting all tickets without filters."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Tickets"}
    )
    
    assert len(result["items"]) == 6
    assert all("ticket_id" in item for item in result["items"])


@pytest.mark.anyio
async def test_jira_get_items_filter_with_eq_operator(db_with_initial_data):
    """Test OData filter with equality operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "status eq 'Open'"
        }
    )
    
    assert len(result["items"]) == 2
    assert all(item["status"] == "Open" for item in result["items"])


@pytest.mark.anyio
async def test_jira_get_items_filter_with_ne_operator(db_with_initial_data):
    """Test OData filter with not equal operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "status ne 'Open'"
        }
    )
    
    assert len(result["items"]) == 4
    assert all(item["status"] != "Open" for item in result["items"])


@pytest.mark.anyio
async def test_jira_get_items_filter_with_gt_operator(db_with_initial_data):
    """Test OData filter with greater than operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "ticket_id gt 'ITSM-10002'"
        }
    )
    
    assert all(item["ticket_id"] > "ITSM-10002" for item in result["items"])
    assert len(result["items"]) >= 1


@pytest.mark.anyio
async def test_jira_get_items_filter_with_ge_operator(db_with_initial_data):
    """Test OData filter with greater than or equal operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "ticket_id ge 'ITSM-10003'"
        }
    )
    
    assert all(item["ticket_id"] >= "ITSM-10003" for item in result["items"])
    assert len(result["items"]) >= 1


@pytest.mark.anyio
async def test_jira_get_items_filter_with_lt_operator(db_with_initial_data):
    """Test OData filter with less than operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "ticket_id lt 'ITSM-10003'"
        }
    )
    
    assert all(item["ticket_id"] < "ITSM-10003" for item in result["items"])
    assert len(result["items"]) >= 1


@pytest.mark.anyio
async def test_jira_get_items_filter_with_le_operator(db_with_initial_data):
    """Test OData filter with less than or equal operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "ticket_id le 'ITSM-10002'"
        }
    )
    
    assert all(item["ticket_id"] <= "ITSM-10002" for item in result["items"])
    assert len(result["items"]) >= 1


@pytest.mark.anyio
async def test_jira_get_items_filter_with_and_operator(db_with_initial_data):
    """Test OData filter with AND operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "status eq 'In Progress' and priority eq 'Critical'"
        }
    )
    
    assert len(result["items"]) == 1
    assert result["items"][0]["ticket_id"] == "ITSM-10002"
    assert result["items"][0]["status"] == "In Progress"
    assert result["items"][0]["priority"] == "Critical"


@pytest.mark.anyio
async def test_jira_get_items_filter_with_or_operator(db_with_initial_data):
    """Test OData filter with OR operator."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "status eq 'Open' or status eq 'Resolved'"
        }
    )
    
    assert all(item["status"] in ["Open", "Resolved"] for item in result["items"])
    assert len(result["items"]) >= 2


@pytest.mark.anyio
async def test_jira_get_items_filter_invalid_syntax(db_with_initial_data):
    """Test that invalid OData filter syntax raises an error."""
    tool = JiraGetItems()
    
    with pytest.raises(tool.ExecutionError, match="Failed to parse OData filter"):
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "Tickets",
                "filter": "invalid filter syntax"
            }
        )


@pytest.mark.anyio
async def test_jira_get_items_select_specific_fields(db_with_initial_data):
    """Test field selection using OData select."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "select": "ticket_id,summary,status",
            "top": 2
        }
    )
    
    assert len(result["items"]) <= 2
    for item in result["items"]:
        assert "ticket_id" in item
        assert "summary" in item
        assert "status" in item


@pytest.mark.anyio
async def test_jira_get_items_select_includes_primary_keys(db_with_initial_data):
    """Test that select always includes primary keys even if not specified."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "select": "status"
        }
    )
    
    # Primary key (ticket_id) should be included automatically
    for item in result["items"]:
        assert "ticket_id" in item
        assert "status" in item


@pytest.mark.anyio
async def test_jira_get_items_orderby_ascending(db_with_initial_data):
    """Test ordering items in ascending order."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "orderby": "ticket_id asc"
        }
    )
    
    ticket_ids = [item["ticket_id"] for item in result["items"]]
    assert ticket_ids == sorted(ticket_ids)


@pytest.mark.anyio
async def test_jira_get_items_orderby_descending(db_with_initial_data):
    """Test ordering items in descending order."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "orderby": "ticket_id desc"
        }
    )
    
    ticket_ids = [item["ticket_id"] for item in result["items"]]
    assert ticket_ids == sorted(ticket_ids, reverse=True)


@pytest.mark.anyio
async def test_jira_get_items_top_parameter(db_with_initial_data):
    """Test limiting the number of items returned."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "top": 2
        }
    )
    
    assert len(result["items"]) <= 2


@pytest.mark.anyio
async def test_jira_get_items_skip_parameter(db_with_initial_data):
    """Test skipping items for pagination."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "skip": 1,
            "top": 2
        }
    )
    
    # Should return items after skipping the first one
    assert len(result["items"]) <= 2


@pytest.mark.anyio
async def test_jira_get_items_skip_and_top_pagination(db_with_initial_data):
    """Test pagination using skip and top together."""
    tool = JiraGetItems()
    
    # Get first page
    page1 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "skip": 0,
            "top": 2,
            "orderby": "ticket_id asc"
        }
    )
    
    # Get second page
    page2 = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "skip": 2,
            "top": 2,
            "orderby": "ticket_id asc"
        }
    )
    
    # Ensure no overlap
    ids1 = {item["ticket_id"] for item in page1["items"]}
    ids2 = {item["ticket_id"] for item in page2["items"]}
    assert len(ids1.intersection(ids2)) == 0


@pytest.mark.anyio
async def test_jira_get_items_combined_all_parameters(db_with_initial_data):
    """Test combining filter, select, orderby, skip, and top."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "priority eq 'High'",
            "select": "ticket_id,summary,status",
            "orderby": "ticket_id asc",
            "skip": 0,
            "top": 10
        }
    )
    
    # Verify filter worked (all items should have High priority)
    # Note: priority won't be in result due to select, but filter should have been applied
    for item in result["items"]:
        assert "ticket_id" in item
        assert "summary" in item
        assert "status" in item
    
    # Verify top
    assert len(result["items"]) <= 10


@pytest.mark.anyio
async def test_jira_get_items_hardware_assets(db_with_initial_data):
    """Test getting all hardware assets."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "HardwareAssets"}
    )
    
    assert len(result["items"]) == 8
    assert all("asset_id" in item for item in result["items"])


@pytest.mark.anyio
async def test_jira_get_items_filter_assigned_assets(db_with_initial_data):
    """Test filtering hardware assets by assignment using OData."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "HardwareAssets",
            "filter": "assigned_to_employee_id eq 'EMP-00123'"
        }
    )
    
    assert len(result["items"]) == 2
    assert all(item["assigned_to_employee_id"] == "EMP-00123" for item in result["items"])


@pytest.mark.anyio
async def test_jira_get_items_invalid_table(db_with_initial_data):
    """Test error for invalid table name."""
    tool = JiraGetItems()
    
    with pytest.raises(tool.ExecutionError, match="Input should be"):
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable"}
        )


@pytest.mark.anyio
async def test_jira_get_items_no_matches(db_with_initial_data):
    """Test filtering with no matching results."""
    tool = JiraGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "filter": "status eq 'Nonexistent'"
        }
    )
    
    assert len(result["items"]) == 0


def test_jira_get_items_tool_properties():
    """Test that the tool has the correct properties."""
    tool = JiraGetItems()
    
    assert tool.name == "get_items"
    assert "odata" in tool.description.lower() or "OData" in tool.description
    
    # Test input schema
    properties = tool.input_schema.get("properties", {})
    assert "filter" in properties
    assert "select" in properties
    assert "orderby" in properties
    assert "top" in properties
    assert "skip" in properties
    
    # Test output schema
    assert "items" in tool.output_schema.get("required", [])
