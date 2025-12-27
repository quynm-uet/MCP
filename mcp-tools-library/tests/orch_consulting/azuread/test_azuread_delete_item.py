"""Tests for azuread_delete_item tool."""

import pytest
from mcp_tools_library.orch_consulting.azuread.tools.azuread_delete_item import AzureadDeleteItem
from mcp_tools_library.orch_consulting.azuread.tools.azuread_get_item import AzureadGetItem


@pytest.mark.anyio
async def test_azuread_delete_item_user(db_with_initial_data):
    """Test deleting a user."""
    tool = AzureadDeleteItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "id": "user-12345-abcd"}
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_delete_item_device(db_with_initial_data):
    """Test deleting a device."""
    tool = AzureadDeleteItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Devices", "id": "device-mob-001"}
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_delete_item_group_membership(db_with_initial_data):
    """Test deleting a group membership with composite key."""
    tool = AzureadDeleteItem()
    
    composite_key = "group-proj-2025-001+jane.doe@northbridge.com"
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "GroupMemberships", "id": composite_key}
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_delete_item_not_found(db_with_initial_data):
    """Test deleting non-existent item."""
    tool = AzureadDeleteItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "Users", "id": "user-nonexistent"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_delete_item_invalid_table(db_with_initial_data):
    """Test deleting from invalid table."""
    tool = AzureadDeleteItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable", "id": "some-id"}
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_delete_item_persists(db_with_initial_data):
    """Test that deletion persists in database."""
    delete_tool = AzureadDeleteItem()
    get_tool = AzureadGetItem()
    
    # Delete user
    await delete_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "id": "user-12345-abcd"}
    )
    
    # Verify item is gone
    with pytest.raises(Exception) as exc_info:
        await get_tool.run_with_validation(
            db_with_initial_data,
            {"table": "Users", "id": "user-12345-abcd"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_delete_item_composite_key_format(db_with_initial_data):
    """Test deleting membership with correct composite key format."""
    delete_tool = AzureadDeleteItem()
    get_tool = AzureadGetItem()
    
    composite_key = "group-proj-2025-001+john.smith@northbridge.com"
    
    # Verify item exists first
    result = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "GroupMemberships", "id": composite_key}
    )
    assert result["item"]["group_id"] == "group-proj-2025-001"
    assert result["item"]["upn"] == "john.smith@northbridge.com"
    
    # Delete it
    result = await delete_tool.run_with_validation(
        db_with_initial_data,
        {"table": "GroupMemberships", "id": composite_key}
    )
    assert result["success"] is True
    
    # Verify it's deleted
    with pytest.raises(Exception):
        await get_tool.run_with_validation(
            db_with_initial_data,
            {"table": "GroupMemberships", "id": composite_key}
        )
