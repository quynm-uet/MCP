"""Tests for core_banking_api_check_access tool."""

import pytest
from mcp_core import Tool

from mcp_tools_library.sandbox_neobank_support.main.tools.core_banking_api_check_access import (
    CheckAccessTool,
)


class TestCoreBankingCheckAccess:
    @pytest.fixture
    def check_access_tool(self):
        """Create an instance of the Check Access tool."""
        return CheckAccessTool()

    @pytest.mark.anyio
    async def test_check_access_success(self, check_access_tool, db):
        """Test successful Core Banking access check."""
        # Arrange
        request_data = {
            "employee_email": "john.smith@vdb.com",
        }

        # Act
        result = await check_access_tool.run_with_validation(db, request_data)

        # Assert
        assert result["has_access"] is True
        assert result["access_level"] == "read_only"
        assert result.get("granted_at") is not None

    @pytest.mark.anyio
    async def test_check_access_read_write(self, check_access_tool, db):
        """Test check access for read-write user."""
        # Arrange
        request_data = {
            "employee_email": "emma.wilson@vdb.com",
        }

        # Act
        result = await check_access_tool.run_with_validation(db, request_data)

        # Assert
        assert result["has_access"] is True
        assert result["access_level"] == "read_write"

    @pytest.mark.anyio
    async def test_check_access_admin(self, check_access_tool, db):
        """Test check access for admin user."""
        # Arrange
        request_data = {
            "employee_email": "jennifer.brown@vdb.com",
        }

        # Act
        result = await check_access_tool.run_with_validation(db, request_data)

        # Assert
        assert result["has_access"] is True
        assert result["access_level"] == "admin"

    @pytest.mark.anyio
    async def test_check_access_employee_not_found(self, check_access_tool, db):
        """Test that nonexistent employee raises error."""
        # Arrange
        request_data = {
            "employee_email": "nonexistent@vdb.com",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Employee not found"):
            await check_access_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_check_access_no_access(self, check_access_tool, db):
        """Test that employee without Core Banking access raises error."""
        # Arrange
        request_data = {
            "employee_email": "lisa.chen@vdb.com",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="No Core Banking access found"):
            await check_access_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_check_access_missing_email(self, check_access_tool, db):
        """Test that missing employee_email raises validation error."""
        # Arrange
        request_data = {}

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Input validation failed"):
            await check_access_tool.run_with_validation(db, request_data)
