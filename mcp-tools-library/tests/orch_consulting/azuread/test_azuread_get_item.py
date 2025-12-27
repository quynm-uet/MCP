"""Tests for azuread_get_item tool."""

import pytest
from mcp_tools_library.orch_consulting.azuread.tools.azuread_get_item import AzureadGetItem


@pytest.mark.anyio
async def test_azuread_get_item_user_success(db_with_initial_data):
    """Test successfully getting a user by ID."""
    tool = AzureadGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "id": "user-12345-abcd"}
    )
    
    assert result["item"]["user_id"] == "user-12345-abcd"
    assert result["item"]["email"] == "jane.doe@northbridge.com"
    assert result["item"]["account_enabled"] is True


@pytest.mark.anyio
async def test_azuread_get_item_device_success(db_with_initial_data):
    """Test successfully getting a device by ID."""
    tool = AzureadGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Devices", "id": "device-mob-001"}
    )
    
    assert result["item"]["device_id"] == "device-mob-001"
    assert result["item"]["status"] == "Active"


@pytest.mark.anyio
async def test_azuread_get_item_group_membership_success(db_with_initial_data):
    """Test successfully getting a group membership by composite key."""
    tool = AzureadGetItem()
    
    # Composite key format: group_id+upn
    composite_key = "group-proj-2025-001+jane.doe@northbridge.com"
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "GroupMemberships", "id": composite_key}
    )
    
    assert result["item"]["group_id"] == "group-proj-2025-001"
    assert result["item"]["upn"] == "jane.doe@northbridge.com"
    assert result["item"]["group_name"] == "PRJ-2025-001-Team"


@pytest.mark.anyio
async def test_azuread_get_item_not_found(db_with_initial_data):
    """Test getting a non-existent item."""
    tool = AzureadGetItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "Users", "id": "user-nonexistent"}
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_get_item_invalid_table(db_with_initial_data):
    """Test getting item from invalid table."""
    tool = AzureadGetItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable", "id": "some-id"}
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_get_item_user_all_fields(db_with_initial_data):
    """Test that all user fields are returned."""
    tool = AzureadGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "id": "user-12345-abcd"}
    )
    
    # Check all required fields
    assert "user_id" in result["item"]
    assert "email" in result["item"]
    assert "account_enabled" in result["item"]
    
    # Check optional fields are present
    assert "account_status" in result["item"]
    assert "mfa_status" in result["item"]
    assert "last_signin" in result["item"]
    assert "powerbi_license" in result["item"]
    assert "license_status" in result["item"]
    assert "usb_access_enabled" in result["item"]


@pytest.mark.anyio
async def test_azuread_get_item_device_all_fields(db_with_initial_data):
    """Test that all device fields are returned."""
    tool = AzureadGetItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Devices", "id": "device-mob-002"}
    )
    
    # Check all required fields
    assert "device_id" in result["item"]
    assert "status" in result["item"]
    
    # Check optional fields are present
    assert "wipe_command" in result["item"]
    assert "disabled_reason" in result["item"]
    
    # Check values match test data
    assert result["item"]["status"] == "Pending Wipe"
    assert result["item"]["wipe_command"] == "Pending"


@pytest.mark.anyio
async def test_azuread_get_item_group_membership_all_fields(db_with_initial_data):
    """Test that all group membership fields are returned."""
    tool = AzureadGetItem()
    
    composite_key = "group-proj-2025-001+jane.doe@northbridge.com"
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "GroupMemberships", "id": composite_key}
    )
    
    # Check all required fields
    assert "group_id" in result["item"]
    assert "group_name" in result["item"]
    assert "upn" in result["item"]
    
    # Check optional fields are present
    assert "added_at" in result["item"]
    assert "added_by" in result["item"]
    assert "purpose" in result["item"]
    assert "expiration_date" in result["item"]
