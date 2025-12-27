"""Tests for create_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.salesforce.tools.create_item import (
    CreateItem,
    CreateItemInput,
)
from mcp_core.tool import Tool


class TestCreateItem:
    """Test suite for create_item tool."""

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_account_success(self, db_with_initial_data, anyio_backend):
        """Test successful account creation."""
        tool = CreateItem()
        request = CreateItemInput(
            table="Accounts",
            item={
                "legal_name": "Test Corporation Ltd",
                "main_segment": "Technology",
                "country_of_domicile": "US",
                "is_active": True,
                "kyc_status": "Approved",
                "primary_rm_employee_id": "EMP-001"
            }
        )

        response = await tool.run(db_with_initial_data, request)

        assert response is not None
        assert response.item is not None
        assert "account_id" in response.item
        assert response.item["account_id"].startswith("ACC-")
        assert response.item["legal_name"] == "Test Corporation Ltd"
        assert response.item["main_segment"] == "Technology"
        assert "created_at" in response.item
        assert "updated_at" in response.item

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_employee_success(self, db_with_initial_data, anyio_backend):
        """Test successful employee creation."""
        tool = CreateItem()
        request = CreateItemInput(
            table="Employees",
            item={
                "first_name": "John",
                "last_name": "Smith",
                "email": "john.smith@corporatebank.com",
                "job_title": "Relationship Manager",
                "department": "Corporate Banking",
                "employment_status": "Active"
            }
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert "employee_id" in response.item
        assert response.item["employee_id"].startswith("EMP-")
        assert response.item["first_name"] == "John"
        assert response.item["last_name"] == "Smith"
        assert response.item["job_title"] == "Relationship Manager"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_client_contact_success(
        self, db_with_initial_data, anyio_backend
    ):
        """Test successful client contact creation."""
        tool = CreateItem()
        request = CreateItemInput(
            table="ClientContacts",
            item={
                "account_id": "ACC-001",
                "first_name": "Jane",
                "last_name": "Doe",
                "job_title": "CFO",
                "email": "jane.doe@client.com",
                "phone_number": "+1-555-0123",
                "status": "Active",
                "is_active": True
            }
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert "client_employee_id" in response.item
        assert response.item["client_employee_id"].startswith("CC-")
        assert response.item["first_name"] == "Jane"
        assert response.item["last_name"] == "Doe"
        assert response.item["account_id"] == "ACC-001"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_client_meeting_success(
        self, db_with_initial_data, anyio_backend
    ):
        """Test successful client meeting creation."""
        tool = CreateItem()
        request = CreateItemInput(
            table="ClientMeetings",
            item={
                "account_id": "ACC-001",
                "client_employee_id": "CC-001",
                "owner_employee_id": "EMP-001",
                "subject": "Quarterly Business Review",
                "meeting_type": "Relationship Review",
                "meeting_date": "2025-02-15"
            }
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert "meeting_id" in response.item
        assert response.item["meeting_id"].startswith("MTG-")
        assert response.item["subject"] == "Quarterly Business Review"
        assert response.item["meeting_type"] == "Relationship Review"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_action_item_success(
        self, db_with_initial_data, anyio_backend
    ):
        """Test successful action item creation."""
        tool = CreateItem()
        request = CreateItemInput(
            table="ActionItems",
            item={
                "meeting_id": "MTG-001",
                "account_id": "ACC-001",
                "description": "Gather all required documentation for loan application",
                "assigned_to_employee_id": "EMP-001",
                "created_by_employee_id": "EMP-001",
                "status": "Open",
                "due_date": "2025-02-20"
            }
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert "action_item_id" in response.item
        assert response.item["action_item_id"].startswith("AI-")
        assert response.item["description"] == "Gather all required documentation for loan application"
        assert response.item["status"] == "Open"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_prospect_success(self, db_with_initial_data, anyio_backend):
        """Test successful prospect creation."""
        tool = CreateItem()
        request = CreateItemInput(
            table="Prospects",
            item={
                "legal_name": "Future Tech Inc",
                "main_segment": "Technology",
                "country_of_domicile": "US",
                "stage": "Discovery",
                "source": "Referral",
                "created_by_employee_id": "EMP-001"
            }
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.item is not None
        assert "prospect_id" in response.item
        assert response.item["prospect_id"].startswith("PROS-")
        assert response.item["legal_name"] == "Future Tech Inc"
        assert response.item["stage"] == "Discovery"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_item_generates_unique_ids(
        self, db_with_initial_data, anyio_backend
    ):
        """Test that each item gets a unique ID."""
        tool = CreateItem()
        request1 = CreateItemInput(
            table="Accounts",
            item={
                "legal_name": "Company A",
                "main_segment": "Other",
                "country_of_domicile": "US",
                "is_active": True,
                "kyc_status": "Approved"
            }
        )
        request2 = CreateItemInput(
            table="Accounts",
            item={
                "legal_name": "Company B",
                "main_segment": "Other",
                "country_of_domicile": "US",
                "is_active": True,
                "kyc_status": "Approved"
            }
        )

        response1 = await tool.run(db_with_initial_data, request1)
        response2 = await tool.run(db_with_initial_data, request2)

        assert response1.item["account_id"] != response2.item["account_id"]

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_item_sets_timestamps(
        self, db_with_initial_data, anyio_backend
    ):
        """Test that timestamps are automatically set."""
        tool = CreateItem()
        request = CreateItemInput(
            table="Accounts",
            item={
                "legal_name": "Timestamp Test Corp",
                "main_segment": "Technology",
                "country_of_domicile": "US",
                "is_active": True,
                "kyc_status": "Approved"
            }
        )

        response = await tool.run(db_with_initial_data, request)

        assert "created_at" in response.item
        assert "updated_at" in response.item
        assert response.item["created_at"] is not None
        assert response.item["updated_at"] is not None

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_item_batch(self, db_with_initial_data, anyio_backend):
        """Test batch creation of items."""
        tool = CreateItem()
        request = CreateItemInput(
            table="Employees",
            items=[
                {
                    "first_name": "Alice",
                    "last_name": "Johnson",
                    "email": "alice.johnson@corporatebank.com",
                    "job_title": "Credit Analyst",
                    "department": "Risk Management",
                    "employment_status": "Active"
                },
                {
                    "first_name": "Bob",
                    "last_name": "Williams",
                    "email": "bob.williams@corporatebank.com",
                    "job_title": "Risk Analyst",
                    "department": "Corporate Banking",
                    "employment_status": "Active"
                }
            ]
        )

        response = await tool.run(db_with_initial_data, request)

        assert response.items is not None
        assert len(response.items) == 2
        assert all(item["employee_id"].startswith("EMP-") for item in response.items)
        assert response.items[0]["first_name"] == "Alice"
        assert response.items[1]["first_name"] == "Bob"

    @pytest.mark.anyio
    @pytest.mark.parametrize("anyio_backend", ["asyncio", "trio"])
    async def test_create_item_invalid_table(self, db_with_initial_data, anyio_backend):
        """Test error with invalid table name."""
        tool = CreateItem()
        request = CreateItemInput(
            table="InvalidTable",
            item={"field": "value"}
        )

        with pytest.raises(Tool.ExecutionError) as exc_info:
            await tool.run(db_with_initial_data, request)

        assert "not found" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower()
