"""Tests for get_item tool."""

import pytest

from mcp_tools_library.internal_retail.azure.models import TableName
from mcp_tools_library.internal_retail.azure.tools.get_item import (
    GetItemInput,
    GetItemTool,
)


class TestGetItemTool:
    """Test cases for GetItemTool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of GetItemTool."""
        return GetItemTool()

    @pytest.mark.anyio
    async def test_get_user_by_id_success(self, tool, db_fixture):
        """Test successfully retrieving a user by ID."""
        # Arrange
        request = GetItemInput(table=TableName.USERS, id="USER-00123")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["user_id"] == "USER-00123"
        assert result["item"]["email"] == "alice.johnson@company.com"
        assert result["item"]["title"] == "Senior Analyst"
        assert result["item"]["department"] == "Technology"

    @pytest.mark.anyio
    async def test_get_user_with_select(self, tool, db_fixture):
        """Test retrieving a user with field selection."""
        # Arrange
        request = GetItemInput(
            table=TableName.USERS, id="USER-00123", select=["email", "title", "department", "teams_id"]
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert "user_id" in result["item"]  # Primary key always included
        assert "email" in result["item"]
        assert "title" in result["item"]
        assert "department" in result["item"]
        assert "teams_id" in result["item"]
        assert "mailbox_id" not in result["item"]  # Not selected

    @pytest.mark.anyio
    async def test_get_device_by_id(self, tool, db_fixture):
        """Test retrieving a device by ID."""
        # Arrange
        request = GetItemInput(table=TableName.DEVICES, id="DEV-00001")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["device_id"] == "DEV-00001"
        assert result["item"]["serial"] == "SN123456789"
        assert result["item"]["status"] == "Assigned"
        assert result["item"]["assigned_to_user_id"] == "USER-00123"

    @pytest.mark.anyio
    async def test_get_group_by_id(self, tool, db_fixture):
        """Test retrieving a group by ID."""
        # Arrange
        request = GetItemInput(table=TableName.GROUPS, id="GRP-0001")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["group_id"] == "GRP-0001"
        assert result["item"]["name"] == "VPN-Users"

    @pytest.mark.anyio
    async def test_get_group_membership_by_composite_id(self, tool, db_fixture):
        """Test retrieving a group membership by composite ID."""
        # Arrange
        request = GetItemInput(table=TableName.GROUP_MEMBERSHIPS, id="GRP-0001|USER-00123")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["group_id"] == "GRP-0001"
        assert result["item"]["user_id"] == "USER-00123"

    @pytest.mark.anyio
    async def test_get_license_by_id(self, tool, db_fixture):
        """Test retrieving a license by user ID."""
        # Arrange
        request = GetItemInput(table=TableName.LICENSES, id="USER-00123")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["user_id"] == "USER-00123"
        assert "license_sku_ids" in result["item"]
        assert result["item"]["license_sku_ids"] == ["E3", "P1"]

    @pytest.mark.anyio
    async def test_get_user_with_is_guest_field(self, tool, db_fixture):
        """Test retrieving a user and checking is_guest field is present."""
        # Arrange
        request = GetItemInput(table=TableName.USERS, id="USER-00123")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["user_id"] == "USER-00123"
        # is_guest field should be present (can be None if not set)
        assert "is_guest" in result["item"]

    @pytest.mark.anyio
    async def test_get_item_not_found(self, tool, db_fixture):
        """Test error when item is not found."""
        # Arrange
        request = GetItemInput(table=TableName.USERS, id="USER-99999")

        # Act & Assert
        with pytest.raises(Exception) as excinfo:
            await tool.run_with_validation(db_fixture, request)

        assert "not found" in str(excinfo.value).lower()

    def test_tool_properties(self, tool):
        """Test that the tool has the correct properties."""
        assert tool.name == "get_item"
        assert "retrieve a single item" in tool.description.lower()

        # Test input schema
        assert "type" in tool.input_schema
        assert "required" in tool.input_schema
        assert "table" in tool.input_schema["required"]
        assert "id" in tool.input_schema["required"]

        # Test output schema
        assert "type" in tool.output_schema
        assert "required" in tool.output_schema
        assert "item" in tool.output_schema["required"]
