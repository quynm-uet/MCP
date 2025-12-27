"""Tests for azuread_create_item tool."""

import pytest
from mcp_tools_library.orch_consulting.azuread.tools.azuread_create_item import AzureadCreateItem
from mcp_tools_library.orch_consulting.azuread.tools.azuread_get_item import AzureadGetItem


@pytest.mark.anyio
async def test_azuread_create_item_user(db_with_initial_data):
    """Test creating a new user."""
    tool = AzureadCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "item": {
                "user_id": "user-new-001",
                "email": "new.user@northbridge.com",
                "account_enabled": True,
                "account_status": "Active",
                "mfa_status": "Enabled"
            }
        }
    )
    
    assert "id" in result
    assert result["id"] == "user-new-001"


@pytest.mark.anyio
async def test_azuread_create_item_device(db_with_initial_data):
    """Test creating a new device."""
    tool = AzureadCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Devices",
            "item": {
                "device_id": "device-new-001",
                "status": "Active"
            }
        }
    )
    
    assert "id" in result
    assert result["id"] == "device-new-001"


@pytest.mark.anyio
async def test_azuread_create_item_group_membership(db_with_initial_data):
    """Test creating a new group membership with composite key."""
    tool = AzureadCreateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "GroupMemberships",
            "item": {
                "group_id": "group-new-team",
                "group_name": "New-Team-Group",
                "upn": "new.user@northbridge.com",
                "added_by": "EMP-99999",
                "purpose": "Test membership"
            }
        }
    )
    
    assert "id" in result
    # Should return composite key format
    assert result["id"] == "group-new-team+new.user@northbridge.com"


@pytest.mark.anyio
async def test_azuread_create_item_missing_required_fields(db_with_initial_data):
    """Test creating item with missing required fields."""
    tool = AzureadCreateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "Users",
                "item": {
                    "email": "incomplete@northbridge.com"
                    # Missing required field: user_id, account_enabled
                }
            }
        )
    
    assert "failed to create" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_create_item_invalid_table(db_with_initial_data):
    """Test creating item in invalid table."""
    tool = AzureadCreateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "InvalidTable",
                "item": {"id": "test"}
            }
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_create_item_duplicate_user(db_with_initial_data):
    """Test creating duplicate user."""
    tool = AzureadCreateItem()
    
    # Try to create user with existing user_id
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "Users",
                "item": {
                    "user_id": "user-12345-abcd",  # Already exists
                    "email": "duplicate@northbridge.com",
                    "account_enabled": True
                }
            }
        )
    
    assert "already exists" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_create_item_duplicate_membership(db_with_initial_data):
    """Test creating duplicate group membership."""
    tool = AzureadCreateItem()
    
    # Try to create membership that already exists
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "GroupMemberships",
                "item": {
                    "group_id": "group-proj-2025-001",
                    "group_name": "PRJ-2025-001-Team",
                    "upn": "jane.doe@northbridge.com"  # Already exists
                }
            }
        )
    
    assert "already exists" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_create_item_persists(db_with_initial_data):
    """Test that created item persists in database."""
    create_tool = AzureadCreateItem()
    get_tool = AzureadGetItem()
    
    # Create new user
    create_result = await create_tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "item": {
                "user_id": "user-persist-001",
                "email": "persist@northbridge.com",
                "account_enabled": True
            }
        }
    )
    
    assert create_result["id"] == "user-persist-001"
    
    # Verify it can be retrieved
    get_result = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "id": "user-persist-001"}
    )
    
    assert get_result["item"]["user_id"] == "user-persist-001"
    assert get_result["item"]["email"] == "persist@northbridge.com"
