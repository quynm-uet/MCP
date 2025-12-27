"""Tests for azuread_get_items tool with OData support."""

import pytest
from mcp_tools_library.orch_consulting.azuread.tools.azuread_get_items import AzureadGetItems


@pytest.mark.anyio
async def test_azuread_get_items_all_users(db_with_initial_data):
    """Test getting all users without filter."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users"}
    )
    
    assert "items" in result
    assert len(result["items"]) > 0
    # Should have at least 6 users from initial data
    assert len(result["items"]) >= 6


@pytest.mark.anyio
async def test_azuread_get_items_filter_by_account_enabled(db_with_initial_data):
    """Test filtering users by account_enabled status using OData."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "filter": "accountEnabled eq true"}
    )
    
    assert "items" in result
    # All returned users should have account_enabled=True
    for user in result["items"]:
        assert user["account_enabled"] is True


@pytest.mark.anyio
async def test_azuread_get_items_filter_by_mfa_status(db_with_initial_data):
    """Test filtering users by MFA status using OData."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "filter": "mfaStatus eq 'Not Registered'"}
    )
    
    assert "items" in result
    # Should find users with mfa_status='Not Registered'
    assert len(result["items"]) > 0
    for user in result["items"]:
        assert user["mfa_status"] == "Not Registered"


@pytest.mark.anyio
async def test_azuread_get_items_filter_by_license(db_with_initial_data):
    """Test filtering users by PowerBI license using OData."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "filter": "powerbiLicense eq 'Assigned'"}
    )
    
    assert "items" in result
    # Should find users with powerbi_license='Assigned'
    assert len(result["items"]) > 0
    for user in result["items"]:
        assert user["powerbi_license"] == "Assigned"


@pytest.mark.anyio
async def test_azuread_get_items_multiple_filters(db_with_initial_data):
    """Test filtering with multiple criteria using OData AND logic."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {
            "table": "Users",
            "filter": "accountEnabled eq true and mfaStatus eq 'Not Registered'"
        }
    )
    
    assert "items" in result
    # All returned users should match both criteria
    for user in result["items"]:
        assert user["account_enabled"] is True
        assert user["mfa_status"] == "Not Registered"


@pytest.mark.anyio
async def test_azuread_get_items_with_top(db_with_initial_data):
    """Test limiting number of results using OData $top."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "top": 2}
    )
    
    assert "items" in result
    # Should return at most 2 items
    assert len(result["items"]) <= 2


@pytest.mark.anyio
async def test_azuread_get_items_with_skip(db_with_initial_data):
    """Test pagination using OData $skip."""
    tool = AzureadGetItems()
    
    # Get all users first
    all_result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users"}
    )
    
    # Skip first 2 users
    skip_result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "skip": 2, "top": 10}
    )
    
    assert "items" in skip_result
    # Should have fewer items when skipping
    assert len(skip_result["items"]) == len(all_result["items"]) - 2


@pytest.mark.anyio
async def test_azuread_get_items_with_select(db_with_initial_data):
    """Test field selection using OData $select."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "select": "user_id,email", "top": 1}
    )
    
    assert "items" in result
    assert len(result["items"]) > 0
    # Selected fields should be present
    user = result["items"][0]
    assert "user_id" in user
    assert "email" in user


@pytest.mark.anyio
async def test_azuread_get_items_with_orderby(db_with_initial_data):
    """Test sorting using OData $orderby."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "orderby": "email asc"}
    )
    
    assert "items" in result
    assert len(result["items"]) > 0
    # Check that results are sorted by email
    emails = [user["email"] for user in result["items"]]
    assert emails == sorted(emails)


@pytest.mark.anyio
async def test_azuread_get_items_empty_result(db_with_initial_data):
    """Test query that returns no results using OData."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "filter": "email eq 'nonexistent@example.com'"}
    )
    
    assert "items" in result
    assert len(result["items"]) == 0


@pytest.mark.anyio
async def test_azuread_get_items_devices(db_with_initial_data):
    """Test getting devices."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Devices"}
    )
    
    assert "items" in result
    assert len(result["items"]) > 0
    # Check that returned items are devices
    for device in result["items"]:
        assert "device_id" in device
        assert "status" in device


@pytest.mark.anyio
async def test_azuread_get_items_devices_filter(db_with_initial_data):
    """Test filtering devices by status using OData."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Devices", "filter": "status eq 'Active'"}
    )
    
    assert "items" in result
    for device in result["items"]:
        assert device["status"] == "Active"


@pytest.mark.anyio
async def test_azuread_get_items_group_memberships(db_with_initial_data):
    """Test getting group memberships."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "GroupMemberships"}
    )
    
    assert "items" in result
    assert len(result["items"]) > 0
    # Check that returned items are memberships
    for membership in result["items"]:
        assert "group_id" in membership
        assert "upn" in membership
        assert "group_name" in membership


@pytest.mark.anyio
async def test_azuread_get_items_invalid_table(db_with_initial_data):
    """Test querying invalid table."""
    tool = AzureadGetItems()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "InvalidTable"}
        )
    
    assert "invalid table" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_azuread_get_items_default_top(db_with_initial_data):
    """Test that default top is 100."""
    tool = AzureadGetItems()
    
    # Without specifying top, should use default of 100
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users"}
    )
    
    assert "items" in result
    # Should not exceed 100 items (though we have fewer in test data)
    assert len(result["items"]) <= 100


@pytest.mark.anyio
async def test_azuread_get_items_filter_by_group(db_with_initial_data):
    """Test filtering group memberships by group_id using OData."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "GroupMemberships", "filter": "groupId eq 'group-proj-2025-001'"}
    )
    
    assert "items" in result
    # Should find memberships for this group
    assert len(result["items"]) > 0
    for membership in result["items"]:
        assert membership["group_id"] == "group-proj-2025-001"


@pytest.mark.anyio
async def test_azuread_get_items_or_operator(db_with_initial_data):
    """Test OData OR operator."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "filter": "mfaStatus eq 'Enabled' or mfaStatus eq 'Enforced'"}
    )
    
    assert "items" in result
    for user in result["items"]:
        assert user["mfa_status"] in ["Enabled", "Enforced"]


@pytest.mark.anyio
async def test_azuread_get_items_ne_operator(db_with_initial_data):
    """Test OData ne (not equal) operator."""
    tool = AzureadGetItems()
    
    result = await tool.run_with_validation(
        db_with_initial_data,
        {"table": "Users", "filter": "mfaStatus ne 'Not Registered'"}
    )
    
    assert "items" in result
    for user in result["items"]:
        assert user["mfa_status"] != "Not Registered"


@pytest.mark.anyio
async def test_azuread_get_items_invalid_filter(db_with_initial_data):
    """Test invalid OData filter expression."""
    tool = AzureadGetItems()
    
    with pytest.raises(Exception) as exc_info:
        await tool.run_with_validation(
            db_with_initial_data,
            {"table": "Users", "filter": "invalid syntax here"}
        )
    
    assert "invalid" in str(exc_info.value).lower()
