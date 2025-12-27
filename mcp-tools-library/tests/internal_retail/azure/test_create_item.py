"""Tests for create_item tool."""

import pytest

from mcp_tools_library.internal_retail.azure.models import Device, GroupMembership, License, User
from mcp_tools_library.internal_retail.azure.tools.create_item import (
    CreateItemInput,
    CreateItemTool,
)


class TestCreateItemTool:
    """Test cases for CreateItemTool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of CreateItemTool."""
        return CreateItemTool()

    @pytest.mark.anyio
    async def test_create_group_membership_success(self, tool, db_fixture):
        """Test successfully creating a new group membership."""
        # Arrange
        request = CreateItemInput(
            table="GroupMemberships",
            item={"group_id": "GRP-0005", "user_id": "USER-00123"},
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "id" in result
        assert result["id"] == "GRP-0005|USER-00123"

        # Verify the item was created
        memberships = db_fixture.get_all(GroupMembership)
        found_memberships = [m for m in memberships if m.get_id() == "GRP-0005|USER-00123"]
        assert len(found_memberships) == 1

    @pytest.mark.anyio
    async def test_create_device_success(self, tool, db_fixture):
        """Test successfully creating a new device."""
        # Arrange
        request = CreateItemInput(
            table="Devices",
            item={
                "device_id": "DEV-NEW-001",
                "serial": "SN-NEW-123",
                "state": "staged",
                "status": "Assigned",
                "assigned_to_user_id": "USER-00124",
                "mdm_retire": False,
                "accountEnabled": True,
            },
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "id" in result
        assert result["id"] == "DEV-NEW-001"

        # Verify the device was created
        devices = db_fixture.get_all(Device)
        found_devices = [d for d in devices if d.device_id == "DEV-NEW-001"]
        assert len(found_devices) == 1
        assert found_devices[0].serial == "SN-NEW-123"

    @pytest.mark.anyio
    async def test_create_license_success(self, tool, db_fixture):
        """Test successfully creating a new license for a new user."""
        # Arrange - first create a new user, then create license for that user
        user_request = CreateItemInput(
            table="Users",
            item={
                "user_id": "USER-00128",
                "email": "newuser@company.com",
            },
        )
        await tool.run_with_validation(db_fixture, user_request)

        # Now create license for the new user
        license_request = CreateItemInput(
            table="Licenses",
            item={
                "user_id": "USER-00128",
                "license_sku_ids": ["E5", "P1", "M365"],
            },
        )

        # Act
        result = await tool.run_with_validation(db_fixture, license_request)

        # Assert
        assert "id" in result
        assert result["id"] == "USER-00128"

        # Verify the license was created
        licenses = db_fixture.get_all(License)
        found_licenses = [l for l in licenses if l.user_id == "USER-00128"]
        assert len(found_licenses) == 1
        assert found_licenses[0].license_sku_ids == ["E5", "P1", "M365"]

    @pytest.mark.anyio
    async def test_create_user_with_is_guest(self, tool, db_fixture):
        """Test successfully creating a user with is_guest field."""
        # Arrange
        request = CreateItemInput(
            table="Users",
            item={
                "user_id": "USER-00128",
                "email": "guest.user@company.com",
                "is_guest": True,
                "title": "Guest User",
            },
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "id" in result
        assert result["id"] == "USER-00128"

        # Verify the user was created with is_guest field
        users = db_fixture.get_all(User)
        found_users = [u for u in users if u.user_id == "USER-00128"]
        assert len(found_users) == 1
        assert found_users[0].is_guest is True
        assert found_users[0].email == "guest.user@company.com"

    @pytest.mark.anyio
    async def test_create_item_duplicate_primary_key(self, tool, db_fixture):
        """Test error when creating item with duplicate primary key."""
        # Arrange
        request = CreateItemInput(
            table="Users",
            item={
                "user_id": "USER-00123",  # Already exists
                "email": "duplicate@company.com",
            },
        )

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "already exists" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_create_item_invalid_foreign_key(self, tool, db_fixture):
        """Test error when creating item with invalid foreign key."""
        # Arrange
        request = CreateItemInput(
            table="MFAStatus",
            item={
                "user_id": "USER-99999",  # Non-existent user
                "methods": ["authenticator_app"],
                "reset_required": False,
            },
        )

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "invalid relationship" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_create_license_invalid_foreign_key(self, tool, db_fixture):
        """Test error when creating license with invalid foreign key."""
        # Arrange
        request = CreateItemInput(
            table="Licenses",
            item={
                "user_id": "USER-99999",  # Non-existent user
                "license_sku_ids": ["E3"],
            },
        )

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "invalid relationship" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_create_item_invalid_table(self, tool, db_fixture):
        """Test error when table doesn't exist."""
        # Arrange
        request = {"table": "InvalidTable", "item": {"field": "value"}}

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "does not exist" in str(excinfo.value).lower() or "input validation failed" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_create_item_missing_required_field(self, tool, db_fixture):
        """Test error when required field is missing."""
        # Arrange
        request = {
            "table": "Groups",
            "item": {"group_id": "GRP-NEW-001"}  # Missing required 'name'
        }

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "invalid data" in str(excinfo.value).lower() or "field required" in str(excinfo.value).lower() or "input validation failed" in str(excinfo.value).lower()

    def test_tool_properties(self, tool):
        """Test that the tool has the correct properties."""
        assert tool.name == "create_item"
        assert "create a new record" in tool.description.lower()

        # Test input schema
        assert "type" in tool.input_schema
        assert "required" in tool.input_schema
        assert "table" in tool.input_schema["required"]
        assert "item" in tool.input_schema["required"]

        # Test output schema
        assert "type" in tool.output_schema
