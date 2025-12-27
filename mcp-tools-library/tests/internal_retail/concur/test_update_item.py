"""Tests for the UpdateItem tool."""

import pytest

from mcp_tools_library.internal_retail.concur.models import TravelRequest
from mcp_tools_library.internal_retail.concur.tools.update_item import UpdateItem, UpdateItemInput


class TestUpdateItem:
    """Test cases for the UpdateItem tool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of UpdateItem."""
        return UpdateItem()

    @pytest.mark.anyio
    async def test_update_with_id(self, tool, db_fixture):
        """Test updating with ID."""
        request = UpdateItemInput(
            table="TravelRequests",
            id="REQ-00001",
            item={"status": "Submitted"}
        )

        result = await tool.run_with_validation(db_fixture, request)

        # Verify the update was successful
        travel_requests = db_fixture.get_all(TravelRequest)
        updated_request = next((tr for tr in travel_requests if tr.request_id == "REQ-00001"), None)
        assert updated_request is not None
        assert updated_request.status == "Submitted"

    @pytest.mark.anyio
    async def test_update_with_filter(self, tool, db_fixture):
        """Test updating with filter."""
        request = UpdateItemInput(
            table="TravelRequests",
            filter={"request_id": "REQ-00001"},
            item={"status": "Submitted"}
        )

        result = await tool.run_with_validation(db_fixture, request)

        # Verify the update was successful
        travel_requests = db_fixture.get_all(TravelRequest)
        updated_request = next((tr for tr in travel_requests if tr.request_id == "REQ-00001"), None)
        assert updated_request is not None
        assert updated_request.status == "Submitted"

    @pytest.mark.anyio
    async def test_update_nonexistent_table(self, tool, db_fixture):
        """Test error when updating nonexistent table."""
        request = {
            "table": "NonexistentTable",
            "id": "some-id",
            "item": {"field": "value"}
        }

        with pytest.raises(Exception, match="does not exist|Input validation failed"):
            await tool.run_with_validation(db_fixture, request)

    @pytest.mark.anyio
    async def test_update_without_id_or_filter(self, tool, db_fixture):
        """Test error when neither id nor filter provided."""
        request = UpdateItemInput(
            table="TravelRequests",
            item={"status": "Submitted"}
        )

        with pytest.raises(Exception) as exc_info:
            await tool.run_with_validation(db_fixture, request)
        assert "filter' or 'id' must be provided" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_empty_item(self, tool, db_fixture):
        """Test error when updating with empty item."""
        request = UpdateItemInput(
            table="TravelRequests",
            id="REQ-00001",
            item={}
        )

        # Empty item dict should be allowed (no fields to update)
        # But the tool should still work
        result = await tool.run_with_validation(db_fixture, request)
        assert result is not None

    @pytest.mark.anyio
    async def test_update_with_none_values_ignored(self, tool, db_fixture):
        """Test that None values in item are ignored and don't cause validation errors."""
        # Arrange - get original travel request data
        travel_requests = db_fixture.get_all(TravelRequest)
        original_request = next((tr for tr in travel_requests if tr.request_id == "REQ-00001"), None)
        assert original_request is not None
        original_status = original_request.status
        original_approver_id = original_request.approver_id

        request = UpdateItemInput(
            table="TravelRequests",
            id="REQ-00001",
            item={
                "status": None,
                "approver_id": None,
                "user_id": "USER-00123",  # This field should be updated
            }
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        updated_requests = db_fixture.get_all(TravelRequest)
        found_request = next((tr for tr in updated_requests if tr.request_id == "REQ-00001"), None)
        assert found_request is not None
        # Fields with None values should remain unchanged
        assert found_request.status == original_status
        assert found_request.approver_id == original_approver_id
        # Only user_id should be updated
        assert found_request.user_id == "USER-00123"

    @pytest.mark.anyio
    async def test_update_with_all_none_values(self, tool, db_fixture):
        """Test that update succeeds when all fields are None (no-op update)."""
        # Arrange - get original travel request data
        travel_requests = db_fixture.get_all(TravelRequest)
        original_request = next((tr for tr in travel_requests if tr.request_id == "REQ-00001"), None)
        assert original_request is not None
        original_status = original_request.status

        request = UpdateItemInput(
            table="TravelRequests",
            id="REQ-00001",
            item={
                "status": None,
                "approver_id": None,
            }
        )

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert - request should remain unchanged
        updated_requests = db_fixture.get_all(TravelRequest)
        found_request = next((tr for tr in updated_requests if tr.request_id == "REQ-00001"), None)
        assert found_request is not None
        assert found_request.status == original_status

    def test_tool_properties(self, tool):
        """Test that the tool has the correct properties."""
        assert tool.name == "update_item"
        assert "update" in tool.description.lower()

        # Test input schema
        assert "type" in tool.input_schema
        assert "required" in tool.input_schema
        assert "table" in tool.input_schema["required"]
        assert "item" in tool.input_schema["required"]

        # Test output schema
        assert "type" in tool.output_schema
