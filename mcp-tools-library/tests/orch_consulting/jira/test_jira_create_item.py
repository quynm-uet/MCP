"""Tests for jira_create_item tool."""

import pytest
from mcp_tools_library.orch_consulting.jira.tools.create_item import JiraCreateItem
from mcp_tools_library.orch_consulting.jira.models import Ticket, HardwareAsset


@pytest.mark.anyio
async def test_jira_create_item_ticket_success(db_with_initial_data):
    """Test creating a new ticket."""
    tool = JiraCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "item": {
                "ticket_type": "Service Request",
                "category": "Hardware",
                "summary": "New monitor request",
                "description": "Need external monitor for home office",
                "priority": "Medium",
                "requester_employee_id": "EMP-00999"
            }
        }
    )
    
    assert "id" in result
    assert result["id"].startswith("ITSM-")


@pytest.mark.anyio
async def test_jira_create_item_ticket_sequential_id(db_with_initial_data):
    """Test that ticket IDs are sequential."""
    tool = JiraCreateItem()
    
    # Get initial count
    all_tickets = db_with_initial_data.get_all(Ticket)
    initial_count = len(all_tickets)
    expected_num = initial_count + 10001
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "item": {
                "ticket_type": "Incident",
                "summary": "Test ticket",
                "priority": "Low"
            }
        }
    )
    
    assert result["id"] == f"ITSM-{expected_num}"


@pytest.mark.anyio
async def test_jira_create_item_ticket_calculates_due_date(db_with_initial_data):
    """Test that due dates are calculated based on priority."""
    tool = JiraCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "item": {
                "ticket_type": "Service Request",
                "summary": "Critical issue",
                "priority": "Critical"
            }
        }
    )
    
    # Verify ticket was created
    tickets = db_with_initial_data.get_all(Ticket)
    new_ticket = next(t for t in tickets if t.ticket_id == result["id"])
    assert new_ticket.due_date is not None


@pytest.mark.anyio
async def test_jira_create_item_ticket_default_status(db_with_initial_data):
    """Test that default status is Open."""
    tool = JiraCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "item": {
                "ticket_type": "Service Request",
                "summary": "Test ticket"
            }
        }
    )
    
    tickets = db_with_initial_data.get_all(Ticket)
    new_ticket = next(t for t in tickets if t.ticket_id == result["id"])
    assert new_ticket.status.value == "Open"


@pytest.mark.anyio
async def test_jira_create_item_hardware_asset_success(db_with_initial_data):
    """Test creating a new hardware asset."""
    tool = JiraCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "HardwareAssets",
            "item": {
                "serial_number": "TEST123456",
                "asset_tag": "NIP-TEST-001",
                "model": "Test Laptop Model",
                "purchase_date": "2025-11-01",
                "warranty_expiration": "2028-11-01"
            }
        }
    )
    
    assert "id" in result
    assert result["id"].startswith("ASSET-")


@pytest.mark.anyio
async def test_jira_create_item_hardware_asset_sequential_id(db_with_initial_data):
    """Test that asset IDs are sequential."""
    tool = JiraCreateItem()
    
    # Get initial count
    all_assets = db_with_initial_data.get_all(HardwareAsset)
    initial_count = len(all_assets)
    expected_id = f"ASSET-{initial_count + 1:05d}"
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "HardwareAssets",
            "item": {
                "model": "Test Asset"
            }
        }
    )
    
    assert result["id"] == expected_id


@pytest.mark.anyio
async def test_jira_create_item_with_labels(db_with_initial_data):
    """Test creating ticket with labels."""
    tool = JiraCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "item": {
                "ticket_type": "Service Request",
                "summary": "Test with labels",
                "labels": ["Urgent", "New Hire", "Hardware"]
            }
        }
    )
    
    tickets = db_with_initial_data.get_all(Ticket)
    new_ticket = next(t for t in tickets if t.ticket_id == result["id"])
    assert len(new_ticket.labels) == 3


@pytest.mark.anyio
async def test_jira_create_item_invalid_table(db_with_initial_data):
    """Test error for invalid table name."""
    tool = JiraCreateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "InvalidTable",
                "item": {"summary": "Test"}
            }
        )
    
    assert "input should be" in str(exc_info.value).lower()
