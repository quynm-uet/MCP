"""Tests for approver_lookup_api_get_security_contact tool."""

import pytest
from mcp_core import Tool

from mcp_tools_library.sandbox_neobank_support.main.tools.approver_lookup_api_get_security_contact import (
    GetSecurityContactTool,
)


class TestApproverLookupGetSecurityContact:
    @pytest.fixture
    def get_security_contact_tool(self):
        """Create an instance of the Get Security Contact tool."""
        return GetSecurityContactTool()

    @pytest.mark.anyio
    async def test_get_security_contact_success(self, get_security_contact_tool, db):
        """Test successful security contact lookup."""
        # Arrange
        request_data = {}

        # Act
        result = await get_security_contact_tool.run_with_validation(db, request_data)

        # Assert
        # Should return Security Manager (WD-000011) from IT Security department
        assert result["security_contact_email"] == "amanda.lee@vdb.com"
        assert result["security_contact_name"] == "Amanda Lee"
