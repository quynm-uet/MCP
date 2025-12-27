"""Tests for approver_lookup_api_get_manager tool."""

import pytest
from mcp_core import Tool

from mcp_tools_library.sandbox_neobank_support.main.tools.approver_lookup_api_get_manager import (
    GetManagerTool,
)


class TestApproverLookupGetManager:
    @pytest.fixture
    def get_manager_tool(self):
        """Create an instance of the Get Manager tool."""
        return GetManagerTool()

    @pytest.mark.anyio
    async def test_get_manager_success(self, get_manager_tool, db):
        """Test successful manager lookup."""
        # Arrange
        request_data = {
            "email": "john.smith@vdb.com",
        }

        # Act
        result = await get_manager_tool.run_with_validation(db, request_data)

        # Assert
        assert result["manager_email"] == "sarah.jones@vdb.com"
        assert result["manager_name"] == "Sarah Jones"
        assert result["manager_id"] == "WD-000003"

    @pytest.mark.anyio
    async def test_get_manager_for_manager(self, get_manager_tool, db):
        """Test getting manager for a manager (should return their manager)."""
        # Arrange
        request_data = {
            "email": "sarah.jones@vdb.com",
        }

        # Act
        result = await get_manager_tool.run_with_validation(db, request_data)

        # Assert
        assert result["manager_email"] == "michael.rodriguez@vdb.com"
        assert result["manager_name"] == "Michael Rodriguez"
        assert result["manager_id"] == "WD-000002"

    @pytest.mark.anyio
    async def test_get_manager_employee_not_found(self, get_manager_tool, db):
        """Test that nonexistent employee raises error."""
        # Arrange
        request_data = {
            "email": "nonexistent@vdb.com",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Employee not found"):
            await get_manager_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_get_manager_no_manager(self, get_manager_tool, db):
        """Test that employee with no manager raises error."""
        # Arrange - CEO has no manager
        request_data = {
            "email": "lisa.chen@vdb.com",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Employee has no manager"):
            await get_manager_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_get_manager_missing_email(self, get_manager_tool, db):
        """Test that missing email raises validation error."""
        # Arrange
        request_data = {}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Input validation failed"):
            await get_manager_tool.run_with_validation(db, request_data)
