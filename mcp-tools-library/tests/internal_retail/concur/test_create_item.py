"""Tests for the CreateItem tool."""

import pytest

from mcp_tools_library.internal_retail.concur.models import User, TravelRequest
from mcp_tools_library.internal_retail.concur.tools.create_item import CreateItem, CreateItemInput


class TestCreateItem:
    """Test cases for the CreateItem tool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of CreateItem."""
        return CreateItem()

    @pytest.mark.anyio
    async def test_create_user_success(self, tool, db_fixture):
        """Test successfully creating a user."""
        request = CreateItemInput(
            table="Users",
            item={"user_id": "USER-99999", "email": "newuser@example.com"}
        )

        result = await tool.run_with_validation(db_fixture, request)

        assert "id" in result
        assert result["id"] == "USER-99999"

        # Verify the user was created
        users = db_fixture.get_all(User)
        found_users = [u for u in users if u.user_id == "USER-99999"]
        assert len(found_users) == 1

    @pytest.mark.anyio
    async def test_create_travel_request_success(self, tool, db_fixture):
        """Test successfully creating a travel request."""
        request = CreateItemInput(
            table="TravelRequests",
            item={
                "user_id": "USER-00001",  # Use existing user from initial data
                "destinations": ["Mexico City, MX"],
                "dates": {"start": "2025-08-10", "end": "2025-08-12"},
                "purpose": "Vendor meetings",
                "cost_estimate": 18000,
                "status": "Draft"
            }
        )

        result = await tool.run_with_validation(db_fixture, request)

        assert "id" in result
        assert "REQ" in result["id"]

        # Verify the travel request was created
        travel_requests = db_fixture.get_all(TravelRequest)
        found_requests = [tr for tr in travel_requests if tr.request_id == result["id"]]
        assert len(found_requests) == 1

    @pytest.mark.anyio
    async def test_create_nonexistent_table(self, tool, db_fixture):
        """Test error when creating in nonexistent table."""
        request = {
            "table": "NonexistentTable",
            "item": {"field": "value"}
        }

        with pytest.raises(Exception, match="does not exist|Input validation failed"):
            await tool.run_with_validation(db_fixture, request)

    @pytest.mark.anyio
    async def test_create_empty_item(self, tool, db_fixture):
        """Test error when creating with empty item."""
        request = {"table": "Users", "item": {}}

        with pytest.raises(Exception, match="cannot be empty|Input validation failed"):
            await tool.run_with_validation(db_fixture, request)

    @pytest.mark.anyio
    async def test_create_item_invalid_foreign_key(self, tool, db_fixture):
        """Test error when creating item with invalid foreign key."""
        request = CreateItemInput(
            table="TravelRequests",
            item={
                "user_id": "USER-99999",  # Non-existent user
                "destinations": ["Somewhere"],
            }
        )

        with pytest.raises(Exception, match="invalid relationship|references a non-existent"):
            await tool.run_with_validation(db_fixture, request)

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
