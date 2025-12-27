"""Tests for update_item tool."""

import pytest

from mcp_tools_library.internal_retail.azure.models import Device, License, Mfastatu, User
from mcp_tools_library.internal_retail.azure.tools.update_item import (
    UpdateItemInput,
    UpdateItemTool,
)


class TestUpdateItemTool:
    """Test cases for UpdateItemTool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of UpdateItemTool."""
        return UpdateItemTool()

    @pytest.mark.anyio
    async def test_update_mfa_status_by_filter(self, tool, db_fixture):
        """Test updating MFA status using filter."""
        # Arrange
        request = UpdateItemInput(
            table="MFAStatus",
            filter={"user_id": "USER-00123"},
            item={"methods": [], "reset_required": True},
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        # Verify the item was updated
        mfa_statuses = db_fixture.get_all(Mfastatu)
        found_mfa = [m for m in mfa_statuses if m.user_id == "USER-00123"]
        assert len(found_mfa) == 1
        assert found_mfa[0].methods == []
        assert found_mfa[0].reset_required is True

    @pytest.mark.anyio
    async def test_update_device_by_id(self, tool, db_fixture):
        """Test updating device using ID."""
        # Arrange
        request = UpdateItemInput(table="Devices", id="OLD-0001", item={"status": "RMA"})

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        # Verify the device was updated
        devices = db_fixture.get_all(Device)
        found_devices = [d for d in devices if d.device_id == "OLD-0001"]
        assert len(found_devices) == 1
        assert found_devices[0].status.value == "RMA"

    @pytest.mark.anyio
    async def test_update_user_partial_fields(self, tool, db_fixture):
        """Test updating only some fields of a user."""
        # Arrange
        request = UpdateItemInput(
            table="Users", id="USER-00123", item={"title": "Lead Analyst", "department": "Analytics"}
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        # Verify the user was updated
        users = db_fixture.get_all(User)
        found_users = [u for u in users if u.user_id == "USER-00123"]
        assert len(found_users) == 1
        assert found_users[0].title == "Lead Analyst"
        assert found_users[0].department == "Analytics"
        assert found_users[0].email == "alice.johnson@company.com"  # Unchanged

    @pytest.mark.anyio
    async def test_update_user_is_guest_field(self, tool, db_fixture):
        """Test updating user's is_guest field."""
        # Arrange
        request = UpdateItemInput(
            table="Users", id="USER-00123", item={"is_guest": True}
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        # Verify the user was updated
        users = db_fixture.get_all(User)
        found_users = [u for u in users if u.user_id == "USER-00123"]
        assert len(found_users) == 1
        assert found_users[0].is_guest is True
        # Other fields should remain unchanged
        assert found_users[0].email == "alice.johnson@company.com"

    @pytest.mark.anyio
    async def test_update_license_success(self, tool, db_fixture):
        """Test updating a license."""
        # Arrange
        request = UpdateItemInput(
            table="Licenses",
            filter={"user_id": "USER-00123"},
            item={"license_sku_ids": ["E5", "P1", "M365"]},
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        # Verify the license was updated
        licenses = db_fixture.get_all(License)
        found_licenses = [l for l in licenses if l.user_id == "USER-00123"]
        assert len(found_licenses) == 1
        assert found_licenses[0].license_sku_ids == ["E5", "P1", "M365"]

    @pytest.mark.anyio
    async def test_update_license_by_id(self, tool, db_fixture):
        """Test updating a license by user ID."""
        # Arrange
        request = UpdateItemInput(
            table="Licenses",
            id="USER-00124",
            item={"license_sku_ids": ["E5"]},
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        # Verify the license was updated
        licenses = db_fixture.get_all(License)
        found_licenses = [l for l in licenses if l.user_id == "USER-00124"]
        assert len(found_licenses) == 1
        assert found_licenses[0].license_sku_ids == ["E5"]

    @pytest.mark.anyio
    async def test_update_item_not_found_by_id(self, tool, db_fixture):
        """Test error when updating non-existent item by ID."""
        # Arrange
        request = UpdateItemInput(table="Users", id="USER-99999", item={"title": "New Title"})

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "not found" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_update_item_not_found_by_filter(self, tool, db_fixture):
        """Test error when updating non-existent item by filter."""
        # Arrange
        request = UpdateItemInput(
            table="Groups", filter={"name": "NonExistentGroup"}, item={"name": "Updated"}
        )

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "not found" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_update_item_no_filter_or_id(self, tool, db_fixture):
        """Test error when neither filter nor id is provided."""
        # Arrange
        request = UpdateItemInput(table="Users", item={"title": "New Title"})

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "filter" in str(excinfo.value).lower() and "id" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_update_item_invalid_foreign_key(self, tool, db_fixture):
        """Test error when updating with invalid foreign key."""
        # Arrange
        request = UpdateItemInput(
            table="Devices", id="DEV-00001", item={"assigned_to_user_id": "USER-99999"}  # Non-existent user
        )

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "invalid relationship" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_update_item_invalid_table(self, tool, db_fixture):
        """Test error when table doesn't exist."""
        # Arrange
        request = {"table": "InvalidTable", "id": "SOME-ID", "item": {"field": "value"}}

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "does not exist" in str(excinfo.value).lower() or "input validation failed" in str(excinfo.value).lower()

    @pytest.mark.anyio
    async def test_update_with_none_values_ignored(self, tool, db_fixture):
        """Test that None values in item are ignored and don't cause validation errors."""
        # Arrange - get original user data
        users = db_fixture.get_all(User)
        original_user = next((u for u in users if u.user_id == "USER-00123"), None)
        assert original_user is not None
        original_email = original_user.email
        original_title = original_user.title

        request = UpdateItemInput(
            table="Users",
            id="USER-00123",
            item={
                "email": None,
                "title": None,
                "department": "Updated Department",
            }
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        updated_users = db_fixture.get_all(User)
        found_user = next((u for u in updated_users if u.user_id == "USER-00123"), None)
        assert found_user is not None
        # Fields with None values should remain unchanged
        assert found_user.email == original_email
        assert found_user.title == original_title
        # Only department should be updated
        assert found_user.department == "Updated Department"

    @pytest.mark.anyio
    async def test_update_with_all_none_values(self, tool, db_fixture):
        """Test that update succeeds when all fields are None (no-op update)."""
        # Arrange - get original user data
        users = db_fixture.get_all(User)
        original_user = next((u for u in users if u.user_id == "USER-00123"), None)
        assert original_user is not None
        original_department = original_user.department

        request = UpdateItemInput(
            table="Users",
            id="USER-00123",
            item={
                "email": None,
                "title": None,
                "department": None,
            }
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert - user should remain unchanged
        updated_users = db_fixture.get_all(User)
        found_user = next((u for u in updated_users if u.user_id == "USER-00123"), None)
        assert found_user is not None
        assert found_user.department == original_department

    def test_tool_properties(self, tool):
        """Test that the tool has the correct properties."""
        assert tool.name == "update_item"
        assert "update one or more fields" in tool.description.lower()

        # Test input schema
        assert "type" in tool.input_schema
        assert "required" in tool.input_schema
        assert "table" in tool.input_schema["required"]
        assert "item" in tool.input_schema["required"]

        # Test output schema
        assert "type" in tool.output_schema
