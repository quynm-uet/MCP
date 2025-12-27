"""Tests for azuread_update_item tool."""

import pytest
from mcp_tools_library.orch_consulting.azuread.tools.azuread_update_item import AzureadUpdateItem
from mcp_tools_library.orch_consulting.azuread.tools.azuread_get_item import AzureadGetItem


@pytest.mark.anyio
async def test_azuread_update_item_user_mfa(db_with_initial_data):
    """Test updating user MFA status."""
    tool = AzureadUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "id": "user-12345-abcd",
            "item": {"mfa_status": "Enforced"}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_update_item_user_license(db_with_initial_data):
    """Test updating PowerBI license."""
    tool = AzureadUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "id": "user-67890-efgh",
            "item": {"powerbi_license": "Assigned"}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_update_item_user_account_status(db_with_initial_data):
    """Test updating account enabled status."""
    tool = AzureadUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "id": "user-12345-abcd",
            "item": {"account_enabled": False}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_update_item_user_usb_access(db_with_initial_data):
    """Test updating USB access."""
    tool = AzureadUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "id": "user-12345-abcd",
            "item": {"usb_access_enabled": True}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_update_item_device_status(db_with_initial_data):
    """Test updating device status."""
    tool = AzureadUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Devices",
            "id": "device-mob-001",
            "item": {"status": "Disabled"}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_update_item_device_wipe(db_with_initial_data):
    """Test triggering device wipe."""
    tool = AzureadUpdateItem()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Devices",
            "id": "device-mob-002",
            "item": {"wipe_command": "In Progress"}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_update_item_membership_expiration(db_with_initial_data):
    """Test updating group membership expiration."""
    tool = AzureadUpdateItem()
    
    composite_key = "group-proj-2025-001+jane.doe@northbridge.com"
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "GroupMemberships",
            "id": composite_key,
            "item": {"expiration_date": "2027-12-31"}
        }
    )
    
    assert result["success"] is True


@pytest.mark.anyio
async def test_azuread_update_item_not_found(db_with_initial_data):
    """Test updating non-existent item."""
    tool = AzureadUpdateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "Users",
                "id": "user-nonexistent",
                "item": {"mfa_status": "Enabled"}
            }
        )
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_update_item_invalid_table(db_with_initial_data):
    """Test updating item in invalid table."""
    tool = AzureadUpdateItem()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "InvalidTable",
                "id": "some-id",
                "item": {"field": "value"}
            }
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_update_item_persists(db_with_initial_data):
    """Test that updates persist in database."""
    update_tool = AzureadUpdateItem()
    get_tool = AzureadGetItem()
    
    # Update user
    await update_tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "id": "user-12345-abcd",
            "item": {"mfa_status": "Disabled"}
        }
    )
    
    # Verify change persists
    result = await get_tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "id": "user-12345-abcd"}
    )
    
    assert result["item"]["mfa_status"] == "Disabled"
