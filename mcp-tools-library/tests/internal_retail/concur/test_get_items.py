"""Tests for the GetItems tool."""

import pytest

from mcp_tools_library.internal_retail.concur.models import TableName
from mcp_tools_library.internal_retail.concur.tools.get_items import GetItems, GetItemsInput


class TestGetItems:
    """Test cases for the GetItems tool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of GetItems."""
        return GetItems()

    @pytest.mark.anyio
    async def test_get_all_users(self, tool, db_fixture):
        """Test getting all users without filter."""
        request = GetItemsInput(table=TableName.USERS)

        result = await tool.run_with_validation(db_fixture, request)

        assert len(result["items"]) >= 2  # At least 2 users from initial data

    @pytest.mark.anyio
    async def test_get_items_with_filter_eq(self, tool, db_fixture):
        """Test getting items with OData eq filter."""
        request = GetItemsInput(
            table=TableName.TRAVEL_REQUESTS,
            filter="status eq 'Draft'"
        )

        result = await tool.run_with_validation(db_fixture, request)

        assert len(result["items"]) >= 1
        assert result["items"][0]["status"] == "Draft"

    @pytest.mark.anyio
    async def test_get_items_with_filter_ne(self, tool, db_fixture):
        """Test getting items with OData ne (not equal) filter."""
        # First, get all users to know what exists
        all_users_request = GetItemsInput(table=TableName.USERS)
        all_users = await tool.run_with_validation(db_fixture, all_users_request)

        if len(all_users["items"]) < 2:
            pytest.skip("Need at least 2 users for this test")

        first_user_id = all_users["items"][0]["user_id"]

        # Now filter to exclude the first user
        request = GetItemsInput(
            table=TableName.USERS,
            filter=f"user_id ne '{first_user_id}'"
        )

        result = await tool.run_with_validation(db_fixture, request)

        # Should return all users except the first one
        assert len(result["items"]) == len(all_users["items"]) - 1
        for item in result["items"]:
            assert item["user_id"] != first_user_id

    @pytest.mark.anyio
    async def test_get_items_with_filter_and(self, tool, db_fixture):
        """Test getting items with OData 'and' operator."""
        request = GetItemsInput(
            table=TableName.TRAVEL_REQUESTS,
            filter="status eq 'Draft' and request_id eq 'TR-1-000001'"
        )

        result = await tool.run_with_validation(db_fixture, request)

        # Should only return items matching both conditions
        for item in result["items"]:
            assert item["status"] == "Draft"
            assert item["request_id"] == "TR-1-000001"

    @pytest.mark.anyio
    async def test_get_items_with_filter_or(self, tool, db_fixture):
        """Test getting items with OData 'or' operator."""
        request = GetItemsInput(
            table=TableName.TRAVEL_REQUESTS,
            filter="status eq 'Draft' or status eq 'Submitted'"
        )

        result = await tool.run_with_validation(db_fixture, request)

        # Should return items matching either condition
        for item in result["items"]:
            assert item["status"] in ["Draft", "Submitted"]

    @pytest.mark.anyio
    async def test_get_items_with_filter_gt(self, tool, db_fixture):
        """Test getting items with OData gt (greater than) filter."""
        request = GetItemsInput(
            table=TableName.CORPORATE_CARD_TRANSACTIONS,
            filter="amount gt 50.0"
        )

        result = await tool.run_with_validation(db_fixture, request)

        # All returned items should have amount > 50.0
        for item in result["items"]:
            if item.get("amount") is not None:
                assert item["amount"] > 50.0

    @pytest.mark.anyio
    async def test_get_items_with_filter_ge(self, tool, db_fixture):
        """Test getting items with OData ge (greater than or equal) filter."""
        request = GetItemsInput(
            table=TableName.CORPORATE_CARD_TRANSACTIONS,
            filter="amount ge 50.0"
        )

        result = await tool.run_with_validation(db_fixture, request)

        # All returned items should have amount >= 50.0
        for item in result["items"]:
            if item.get("amount") is not None:
                assert item["amount"] >= 50.0

    @pytest.mark.anyio
    async def test_get_items_with_filter_lt(self, tool, db_fixture):
        """Test getting items with OData lt (less than) filter."""
        request = GetItemsInput(
            table=TableName.CORPORATE_CARD_TRANSACTIONS,
            filter="amount lt 100.0"
        )

        result = await tool.run_with_validation(db_fixture, request)

        # All returned items should have amount < 100.0
        for item in result["items"]:
            if item.get("amount") is not None:
                assert item["amount"] < 100.0

    @pytest.mark.anyio
    async def test_get_items_with_filter_le(self, tool, db_fixture):
        """Test getting items with OData le (less than or equal) filter."""
        request = GetItemsInput(
            table=TableName.CORPORATE_CARD_TRANSACTIONS,
            filter="amount le 100.0"
        )

        result = await tool.run_with_validation(db_fixture, request)

        # All returned items should have amount <= 100.0
        for item in result["items"]:
            if item.get("amount") is not None:
                assert item["amount"] <= 100.0

    @pytest.mark.anyio
    async def test_get_items_with_select(self, tool, db_fixture):
        """Test getting items with OData select."""
        request = GetItemsInput(
            table=TableName.USERS,
            select="user_id"
        )

        result = await tool.run_with_validation(db_fixture, request)

        assert len(result["items"]) > 0
        assert "user_id" in result["items"][0]
        assert "email" not in result["items"][0]

    @pytest.mark.anyio
    async def test_get_items_with_top(self, tool, db_fixture):
        """Test getting items with top limit."""
        request = GetItemsInput(table=TableName.USERS, top=1)

        result = await tool.run_with_validation(db_fixture, request)

        assert len(result["items"]) == 1

    @pytest.mark.anyio
    async def test_get_items_with_orderby(self, tool, db_fixture):
        """Test getting items with ordering."""
        request = GetItemsInput(
            table=TableName.USERS,
            orderby="user_id asc"
        )

        result = await tool.run_with_validation(db_fixture, request)

        assert len(result["items"]) > 0
        # Verify ordering (user_ids should be in ascending order)
        user_ids = [item["user_id"] for item in result["items"]]
        assert user_ids == sorted(user_ids)

    @pytest.mark.anyio
    async def test_get_items_with_skip(self, tool, db_fixture):
        """Test getting items with skip parameter."""
        request = GetItemsInput(
            table=TableName.USERS,
            skip=1,
            top=1
        )

        result = await tool.run_with_validation(db_fixture, request)

        # Should return 1 item after skipping the first one
        assert len(result["items"]) == 1

    @pytest.mark.anyio
    async def test_get_items_combined_parameters(self, tool, db_fixture):
        """Test combining filter, select, orderby, and top."""
        request = GetItemsInput(
            table=TableName.TRAVEL_REQUESTS,
            filter="status eq 'Draft'",
            select="request_id,status",
            orderby="request_id asc",
            top=10
        )

        result = await tool.run_with_validation(db_fixture, request)

        assert len(result["items"]) >= 0
        for item in result["items"]:
            assert "request_id" in item
            assert "status" in item
            assert item["status"] == "Draft"

    @pytest.mark.anyio
    async def test_odata_filter_invalid_syntax(self, tool, db_fixture):
        """Test that invalid OData filter syntax raises an error."""
        request = GetItemsInput(
            table=TableName.USERS,
            filter="invalid syntax here"
        )

        with pytest.raises(tool.ExecutionError, match="Failed to parse OData filter"):
            await tool.run_with_validation(db_fixture, request)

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
