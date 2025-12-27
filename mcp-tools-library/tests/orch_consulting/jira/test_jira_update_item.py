"""Tests for jira_update_item tool."""

import pytest
from mcp_tools_library.orch_consulting.jira.tools.update_item import JiraUpdateItem
from mcp_tools_library.orch_consulting.jira.models import Ticket, HardwareAsset


@pytest.mark.anyio
async def test_jira_update_item_ticket_status(db_with_initial_data):
    """Test updating ticket status."""
    tool = JiraUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "id": "ITSM-10001",
            "item": {"status": "In Progress"}
        }
    )
    
    assert result["success"] is True
    
    # Verify the update
    tickets = db_with_initial_data.get_all(Ticket)
    ticket = next(t for t in tickets if t.ticket_id == "ITSM-10001")
    assert ticket.status.value == "In Progress"


@pytest.mark.anyio
async def test_jira_update_item_ticket_assign(db_with_initial_data):
    """Test assigning a ticket."""
    tool = JiraUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "id": "ITSM-10001",
            "item": {"assigned_to": "EMP-IT-005"}
        }
    )
    
    assert result["success"] is True
    
    tickets = db_with_initial_data.get_all(Ticket)
    ticket = next(t for t in tickets if t.ticket_id == "ITSM-10001")
    assert ticket.assigned_to == "EMP-IT-005"


@pytest.mark.anyio
async def test_jira_update_item_ticket_resolution(db_with_initial_data):
    """Test adding resolution description."""
    tool = JiraUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "id": "ITSM-10002",
            "item": {
                "status": "Resolved",
                "resolution_description": "VPN issue resolved by updating client software",
                "completed_date": "2025-11-25"
            }
        }
    )
    
    assert result["success"] is True
    
    tickets = db_with_initial_data.get_all(Ticket)
    ticket = next(t for t in tickets if t.ticket_id == "ITSM-10002")
    assert ticket.status.value == "Resolved"
    assert ticket.resolution_description == "VPN issue resolved by updating client software"


@pytest.mark.anyio
async def test_jira_update_item_ticket_priority(db_with_initial_data):
    """Test updating ticket priority."""
    tool = JiraUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Tickets",
            "id": "ITSM-10003",
            "item": {"priority": "High"}
        }
    )
    
    assert result["success"] is True
    
    tickets = db_with_initial_data.get_all(Ticket)
    ticket = next(t for t in tickets if t.ticket_id == "ITSM-10003")
    assert ticket.priority.value == "High"


@pytest.mark.anyio
async def test_jira_update_item_hardware_asset_assign(db_with_initial_data):
    """Test assigning a hardware asset."""
    tool = JiraUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "HardwareAssets",
            "id": "ASSET-00004",
            "item": {"assigned_to_employee_id": "EMP-00999"}
        }
    )
    
    assert result["success"] is True
    
    assets = db_with_initial_data.get_all(HardwareAsset)
    asset = next(a for a in assets if a.asset_id == "ASSET-00004")
    assert asset.assigned_to_employee_id == "EMP-00999"


@pytest.mark.anyio
async def test_jira_update_item_hardware_asset_unassign(db_with_initial_data):
    """Test unassigning a hardware asset."""
    tool = JiraUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "HardwareAssets",
            "id": "ASSET-00001",
            "item": {"assigned_to_employee_id": None}
        }
    )
    
    assert result["success"] is True
    
    assets = db_with_initial_data.get_all(HardwareAsset)
    asset = next(a for a in assets if a.asset_id == "ASSET-00001")
    assert asset.assigned_to_employee_id is None


@pytest.mark.anyio
async def test_jira_update_item_ticket_not_found(db_with_initial_data):
    """Test error for non-existent ticket."""
    tool = JiraUpdateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "Tickets",
                "id": "ITSM-99999",
                "item": {"status": "Resolved"}
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_jira_update_item_asset_not_found(db_with_initial_data):
    """Test error for non-existent asset."""
    tool = JiraUpdateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "HardwareAssets",
                "id": "ASSET-99999",
                "item": {"model": "New Model"}
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_jira_update_item_invalid_table(db_with_initial_data):
    """Test error for invalid table name."""
    tool = JiraUpdateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "InvalidTable",
                "id": "TEST-001",
                "item": {"field": "value"}
            }
        )
    
    assert "input should be" in str(exc_info.value).lower()
