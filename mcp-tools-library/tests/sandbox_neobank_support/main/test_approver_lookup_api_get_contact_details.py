"""Tests for approver_lookup_api_get_contact_details tool."""

import pytest
from mcp_core import Tool

from mcp_tools_library.sandbox_neobank_support.main.tools.approver_lookup_api_get_contact_details import (
    GetContactDetailsTool,
)


class TestApproverLookupGetContactDetails:
    @pytest.fixture
    def get_contact_details_tool(self):
        """Create an instance of the Get Contact Details tool."""
        return GetContactDetailsTool()

    @pytest.mark.anyio
    async def test_get_contact_details_available(self, get_contact_details_tool, db):
        """Test contact details for available approver."""
        # Arrange
        request_data = {
            "email": "sarah.jones@vdb.com",
        }

        # Act
        result = await get_contact_details_tool.run_with_validation(db, request_data)

        # Assert
        assert result["name"] == "Sarah Jones"
        assert result["availability_status"] == "available"
        assert result.get("backup_approver_email") is None

    @pytest.mark.anyio
    async def test_get_contact_details_on_leave(self, get_contact_details_tool, db):
        """Test contact details for approver on leave."""
        # Arrange
        request_data = {
            "email": "kevin.miller@vdb.com",
        }

        # Act
        result = await get_contact_details_tool.run_with_validation(db, request_data)

        # Assert
        assert result["name"] == "Kevin Miller"
        assert result["availability_status"] == "on_leave"
        # Should have backup approver (their manager)
        assert result["backup_approver_email"] == "sarah.jones@vdb.com"

    @pytest.mark.anyio
    async def test_get_contact_details_employee_not_found(self, get_contact_details_tool, db):
        """Test that nonexistent approver raises error."""
        # Arrange
        request_data = {
            "email": "nonexistent@vdb.com",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Approver not found"):
            await get_contact_details_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_get_contact_details_missing_email(self, get_contact_details_tool, db):
        """Test that missing email raises validation error."""
        # Arrange
        request_data = {}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Input validation failed"):
            await get_contact_details_tool.run_with_validation(db, request_data)
