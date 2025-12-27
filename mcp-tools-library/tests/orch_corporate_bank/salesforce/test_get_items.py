"""Tests for get_items tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.salesforce.tools.get_items import (
    GetItems,
    GetItemsInput,
)


class TestGetItems:
    """Test suite for get_items tool."""

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_success(self, db_with_initial_data, anyio_backend):
        """Test successful retrieval of items."""
        tool = GetItems()
        request = GetItemsInput(table="Accounts")

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert hasattr(response, "items")
        assert isinstance(response.items, list)
        assert len(response.items) >= 5  # At least 5 accounts from initial_data

        # Verify item structure
        item = response.items[0]
        assert "account_id" in item
        assert "legal_name" in item
        assert "main_segment" in item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_all_tables(self, db_with_initial_data, anyio_backend):
        """Test retrieval from all tables."""
        tool = GetItems()
        
        tables = ["Accounts", "ClientContacts", "Employees", "ClientMeetings", "ActionItems", "Prospects"]
        
        for table in tables:
            request = GetItemsInput(table=table)
            response = await tool.run(db_with_initial_data, request)
            
            assert response is not None
            assert isinstance(response.items, list)
            assert len(response.items) >= 5  # Each table has 5 items

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_with_filter(self, db_with_initial_data, anyio_backend):
        """Test filtering items."""
        tool = GetItems()
        request = GetItemsInput(
            table="Accounts",
            filter="main_segment eq 'Corporate'"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert isinstance(response.items, list)
        # All returned items should match filter
        for item in response.items:
            assert item["main_segment"] == "Corporate"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_with_select(self, db_with_initial_data, anyio_backend):
        """Test field selection."""
        tool = GetItems()
        request = GetItemsInput(
            table="Employees",
            select="employee_id,first_name,job_title"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert len(response.items) > 0
        
        # Verify only selected fields are returned
        item = response.items[0]
        assert "employee_id" in item
        assert "first_name" in item
        assert "job_title" in item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_with_orderby(self, db_with_initial_data, anyio_backend):
        """Test ordering items."""
        tool = GetItems()
        request = GetItemsInput(
            table="Accounts",
            orderby="legal_name asc"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert len(response.items) > 1
        
        # Verify items are ordered (if names are available)
        names = [item.get("legal_name") for item in response.items if item.get("legal_name")]
        if len(names) > 1:
            assert names == sorted(names)

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_with_top(self, db_with_initial_data, anyio_backend):
        """Test limiting number of items."""
        tool = GetItems()
        request = GetItemsInput(
            table="ClientContacts",
            top=2
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert len(response.items) <= 2

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_combined_parameters(
        self, db_with_initial_data, anyio_backend
    ):
        """Test using multiple parameters together."""
        tool = GetItems()
        request = GetItemsInput(
            table="ActionItems",
            filter="status eq 'In Progress'",
            orderby="due_date asc",
            top=3,
            select="action_item_id,description,status,due_date"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert isinstance(response.items, list)
        assert len(response.items) <= 3
        
        for item in response.items:
            assert "action_item_id" in item
            assert "description" in item
            assert "status" in item
            assert item["status"] == "In Progress"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_prospects_with_filter(
        self, db_with_initial_data, anyio_backend
    ):
        """Test filtering prospects by stage."""
        tool = GetItems()
        request = GetItemsInput(
            table="Prospects",
            filter="stage eq 'Qualification'"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        for item in response.items:
            assert item["stage"] == "Qualification"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_empty_result(self, db_with_initial_data, anyio_backend):
        """Test query that returns no results."""
        tool = GetItems()
        request = GetItemsInput(
            table="Accounts",
            filter="account_id eq 'NONEXISTENT'"
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert isinstance(response.items, list)
        assert len(response.items) == 0

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_get_items_idempotent(self, db_with_initial_data, anyio_backend):
        """Test that multiple calls return consistent results."""
        tool = GetItems()
        request = GetItemsInput(table="Employees")

        response1 = await tool.run(db_with_initial_data, request)
        response2 = await tool.run(db_with_initial_data, request)

        assert len(response1.items) == len(response2.items)
        if len(response1.items) > 0:
            assert response1.items[0]["employee_id"] == response2.items[0]["employee_id"]
