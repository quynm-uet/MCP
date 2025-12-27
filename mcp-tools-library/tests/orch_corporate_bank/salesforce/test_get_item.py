"""Tests for get_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.salesforce.tools.get_item import (
    GetItem,
    GetItemInput,
)
from mcp_core.tool import Tool


class TestGetItem:
    """Test suite for get_item tool."""

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_by_id_success(self, db_with_initial_data, anyio_backend):
        """Test successful retrieval of item by id."""
        tool = GetItem()
        request = GetItemInput(
            table="Accounts",
            id="ACC-001"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert response.item is not None
        assert response.item["account_id"] == "ACC-001"
        assert "legal_name" in response.item
        assert "main_segment" in response.item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_by_filter_success(self, db_with_initial_data, anyio_backend):
        """Test successful retrieval of item by filter."""
        tool = GetItem()
        request = GetItemInput(
            table="Employees",
            filter="employee_id eq 'EMP-001'"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert response.item is not None
        assert response.item["employee_id"] == "EMP-001"
        assert "first_name" in response.item or "email" in response.item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_with_select(self, db_with_initial_data, anyio_backend):
        """Test retrieval with field selection."""
        tool = GetItem()
        request = GetItemInput(
            table="Accounts",
            id="ACC-001",
            select="account_id,legal_name,main_segment"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert "account_id" in response.item
        assert "legal_name" in response.item
        assert "main_segment" in response.item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_not_found(self, db_with_initial_data, anyio_backend):
        """Test error when item doesn't exist."""
        tool = GetItem()
        request = GetItemInput(
            table="Accounts",
            id="nonexistent-id"
        )

        with pytest.raises(Tool.ExecutionError) as exc_info:
            await tool.run(db_with_initial_data, request)

        assert "not found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_invalid_table(self, db_with_initial_data, anyio_backend):
        """Test error with invalid table name."""
        tool = GetItem()
        request = GetItemInput(
            table="InvalidTable",
            id="some-id"
        )

        with pytest.raises(Tool.ExecutionError) as exc_info:
            await tool.run(db_with_initial_data, request)

        assert "not found" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower()

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_client_contact(self, db_with_initial_data, anyio_backend):
        """Test retrieval of client contact."""
        tool = GetItem()
        request = GetItemInput(
            table="ClientContacts",
            id="CC-001"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert response.item["client_employee_id"] == "CC-001"
        assert "first_name" in response.item or "email" in response.item
        assert "account_id" in response.item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_meeting(self, db_with_initial_data, anyio_backend):
        """Test retrieval of client meeting."""
        tool = GetItem()
        request = GetItemInput(
            table="ClientMeetings",
            id="MTG-001"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert response.item["meeting_id"] == "MTG-001"
        assert "subject" in response.item
        assert "meeting_type" in response.item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_action_item(self, db_with_initial_data, anyio_backend):
        """Test retrieval of action item."""
        tool = GetItem()
        request = GetItemInput(
            table="ActionItems",
            id="AI-001"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert response.item["action_item_id"] == "AI-001"
        assert "description" in response.item
        assert "status" in response.item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_item_prospect(self, db_with_initial_data, anyio_backend):
        """Test retrieval of prospect."""
        tool = GetItem()
        request = GetItemInput(
            table="Prospects",
            id="PROS-001"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert response.item["prospect_id"] == "PROS-001"
        assert "legal_name" in response.item
        assert "stage" in response.item
