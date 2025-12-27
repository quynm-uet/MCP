"""Tests for the GetItem tool."""

import pytest

from mcp_tools_library.internal_retail.concur.models import TableName, User, TravelRequest
from mcp_tools_library.internal_retail.concur.tools.get_item import GetItem, GetItemInput


class TestGetItem:
    """Test cases for the GetItem tool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of GetItem."""
        return GetItem()

    @pytest.mark.anyio
    async def test_get_user_success(self, tool, db_fixture):
        """Test successfully retrieving a user by ID."""
        # Arrange
        request = GetItemInput(table=TableName.USERS, id="USER-00001")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["user_id"] == "USER-00001"
        assert result["item"]["email"] == "john.smith@company.com"

    @pytest.mark.anyio
    async def test_get_travel_request_success(self, tool, db_fixture):
        """Test successfully retrieving a travel request by ID."""
        # Arrange
        request = GetItemInput(table=TableName.TRAVEL_REQUESTS, id="REQ-00001")

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert result["item"]["request_id"] == "REQ-00001"
        assert result["item"]["user_id"] == "USER-00001"
        assert result["item"]["destinations"] == ["New York", "Boston"]

    @pytest.mark.anyio
    async def test_get_item_with_select(self, tool, db_fixture):
        """Test getting an item with select parameter."""
        # Arrange
        request = GetItemInput(
            table=TableName.TRAVEL_REQUESTS,
            id="REQ-00001",
            select=["user_id", "status"]
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "item" in result
        assert "user_id" in result["item"]
        assert "status" in result["item"]
        assert "request_id" in result["item"]  # ID field always included
        assert "destinations" not in result["item"]  # Not selected

    @pytest.mark.anyio
    async def test_get_nonexistent_id(self, tool, db_fixture):
        """Test error handling when item with ID doesn't exist."""
        # Arrange
        request = GetItemInput(table=TableName.USERS, id="nonexistent-id")

        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            await tool.run_with_validation(db_fixture, request)
        assert "not found" in str(exc_info.value).lower()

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
