"""Tests for get_items tool."""

import pytest

from mcp_tools_library.internal_retail.azure.models import TableName
from mcp_tools_library.internal_retail.azure.tools.get_items import (
    GetItemsInput,
    GetItemsTool,
)


class TestGetItemsTool:
    """Test cases for GetItemsTool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of GetItemsTool."""
        return GetItemsTool()

    @pytest.mark.anyio
    async def test_get_all_users(self, tool, db_fixture):
        """Test retrieving all users without filters."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS)

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 5

    @pytest.mark.anyio
    async def test_get_users_with_filter(self, tool, db_fixture):
        """Test filtering users by department using OData."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, filter="department eq 'Technology'")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 2
        for item in result["items"]:
            assert item["department"] == "Technology"

    @pytest.mark.anyio
    async def test_get_devices_with_status_in_filter(self, tool, db_fixture):
        """Test filtering devices using OR operator for multiple statuses."""
        # Arrange
        request = GetItemsInput(
            table=TableName.DEVICES,
            filter="status eq 'Assigned' or status eq 'Active'",
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 4  # 4 devices with Assigned or Active status
        for item in result["items"]:
            assert item["status"] in ["Assigned", "Active"]

    @pytest.mark.anyio
    async def test_get_items_with_select(self, tool, db_fixture):
        """Test retrieving items with field selection using OData $select."""
        # Arrange
        request = GetItemsInput(table=TableName.GROUPS, select="group_id,name")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            assert "group_id" in item
            assert "name" in item
            assert len(item) == 2  # Only selected fields

    @pytest.mark.anyio
    async def test_get_items_with_orderby_asc(self, tool, db_fixture):
        """Test ordering items in ascending order using OData $orderby."""
        # Arrange
        request = GetItemsInput(table=TableName.GROUPS, orderby="name asc")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        names = [item["name"] for item in result["items"]]
        assert names == sorted(names)

    @pytest.mark.anyio
    async def test_get_items_with_orderby_desc(self, tool, db_fixture):
        """Test ordering items in descending order using OData $orderby."""
        # Arrange
        request = GetItemsInput(table=TableName.GROUPS, orderby="name desc")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        names = [item["name"] for item in result["items"]]
        assert names == sorted(names, reverse=True)

    @pytest.mark.anyio
    async def test_get_items_with_top(self, tool, db_fixture):
        """Test limiting the number of items returned."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, top=2)

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 2

    @pytest.mark.anyio
    async def test_get_items_combined_parameters(self, tool, db_fixture):
        """Test combining filter, select, orderby, and top using OData."""
        # Arrange
        request = GetItemsInput(
            table=TableName.DEVICES,
            filter="assigned_to_user_id eq 'USER-00123' and (status eq 'Assigned' or status eq 'Active')",
            select="device_id",
            orderby="device_id asc",
            top=10,
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 1  # Only 1 device matches the filter
        assert result["items"][0]["device_id"] == "DEV-00001"
        assert len(result["items"][0]) == 1  # Only device_id selected

    @pytest.mark.anyio
    async def test_get_all_licenses(self, tool, db_fixture):
        """Test retrieving all licenses."""
        # Arrange
        request = GetItemsInput(table=TableName.LICENSES)

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 5  # 5 licenses in initial data
        for item in result["items"]:
            assert "user_id" in item
            assert "license_sku_ids" in item

    @pytest.mark.anyio
    async def test_get_licenses_with_filter(self, tool, db_fixture):
        """Test filtering licenses by user_id using OData."""
        # Arrange
        request = GetItemsInput(table=TableName.LICENSES, filter="user_id eq 'USER-00123'")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 1
        assert result["items"][0]["user_id"] == "USER-00123"
        assert result["items"][0]["license_sku_ids"] == ["E3", "P1"]

    @pytest.mark.anyio
    async def test_get_users_with_is_guest_field(self, tool, db_fixture):
        """Test that is_guest field is present in user items."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS)

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            # is_guest field should be present (can be None if not set)
            assert "is_guest" in item

    @pytest.mark.anyio
    async def test_get_items_with_skip_and_top(self, tool, db_fixture):
        """Test pagination using skip and top parameters."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, skip=1, top=2)

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) == 2  # Should return 2 items after skipping 1

    @pytest.mark.anyio
    async def test_odata_filter_with_ne_operator(self, tool, db_fixture):
        """Test OData filter with not equal operator."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, filter="department ne 'Technology'")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            assert item["department"] != "Technology"

    @pytest.mark.anyio
    async def test_odata_filter_with_gt_operator(self, tool, db_fixture):
        """Test OData filter with greater than operator."""
        # Arrange - assuming users have some numeric field or using string comparison
        request = GetItemsInput(table=TableName.USERS, filter="user_id gt 'USER-00123'")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            assert item["user_id"] > "USER-00123"

    @pytest.mark.anyio
    async def test_odata_filter_with_ge_operator(self, tool, db_fixture):
        """Test OData filter with greater than or equal operator."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, filter="user_id ge 'USER-00123'")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            assert item["user_id"] >= "USER-00123"

    @pytest.mark.anyio
    async def test_odata_filter_with_lt_operator(self, tool, db_fixture):
        """Test OData filter with less than operator."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, filter="user_id lt 'USER-00200'")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            assert item["user_id"] < "USER-00200"

    @pytest.mark.anyio
    async def test_odata_filter_with_le_operator(self, tool, db_fixture):
        """Test OData filter with less than or equal operator."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, filter="user_id le 'USER-00200'")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            assert item["user_id"] <= "USER-00200"

    @pytest.mark.anyio
    async def test_odata_filter_with_and_operator(self, tool, db_fixture):
        """Test OData filter with AND operator."""
        # Arrange
        request = GetItemsInput(
            table=TableName.USERS,
            filter="department eq 'Technology' and user_id eq 'USER-00123'"
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) <= 1  # At most 1 user matches both conditions
        if len(result["items"]) == 1:
            assert result["items"][0]["department"] == "Technology"
            assert result["items"][0]["user_id"] == "USER-00123"

    @pytest.mark.anyio
    async def test_odata_filter_invalid_syntax(self, tool, db_fixture):
        """Test that invalid OData filter syntax raises an error."""
        # Arrange
        request = GetItemsInput(table=TableName.USERS, filter="invalid filter syntax")

        # Act & Assert
        with pytest.raises(tool.ExecutionError, match="Failed to parse OData filter"):
            await tool.run_with_validation(db_fixture, request)

    @pytest.mark.anyio
    async def test_select_with_primary_keys_included(self, tool, db_fixture):
        """Test that select always includes primary keys even if not specified."""
        # Arrange
        request = GetItemsInput(table=TableName.GROUPS, select="name")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        for item in result["items"]:
            # Primary key (group_id) should be included automatically
            assert "group_id" in item
            assert "name" in item
            assert len(item) == 2

    @pytest.mark.anyio
    async def test_combined_skip_top_filter_orderby_select(self, tool, db_fixture):
        """Test all OData query options combined."""
        # Arrange
        request = GetItemsInput(
            table=TableName.USERS,
            filter="department eq 'Technology'",
            orderby="user_id asc",
            skip=0,
            top=1,
            select="user_id,email"
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "items" in result
        assert len(result["items"]) <= 1
        if len(result["items"]) == 1:
            assert "user_id" in result["items"][0]
            assert "email" in result["items"][0]
            # Only selected fields should be present
            assert len(result["items"][0]) == 2

    def test_tool_properties(self, tool):
        """Test that the tool has the correct properties."""
        assert tool.name == "get_items"
        assert "odata" in tool.description.lower()

        # Test input schema
        assert "type" in tool.input_schema
        assert "required" in tool.input_schema
        assert "table" in tool.input_schema["required"]

        # Verify OData parameters are present (without $ prefix)
        properties = tool.input_schema.get("properties", {})
        assert "filter" in properties
        assert "select" in properties
        assert "orderby" in properties
        assert "top" in properties
        assert "skip" in properties

        # Test output schema
        assert "type" in tool.output_schema
        assert "required" in tool.output_schema
        assert "items" in tool.output_schema["required"]
