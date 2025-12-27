"""Tests for core_banking_api_get_customer_account tool."""

import pytest
from mcp_core import Tool

from mcp_tools_library.sandbox_neobank_support.main.tools.core_banking_api_get_customer_account import (
    GetCustomerAccountTool,
)


class TestCoreBankingGetCustomerAccount:
    @pytest.fixture
    def get_customer_account_tool(self):
        """Create an instance of the Get Customer Account tool."""
        return GetCustomerAccountTool()

    @pytest.mark.anyio
    async def test_get_customer_account_success(self, get_customer_account_tool, db):
        """Test successful retrieval of customer account."""
        # Arrange
        request_data = {
            "employee_email": "john.smith@vdb.com",
            "customer_id": "CUST001",
        }

        # Act
        result = await get_customer_account_tool.run_with_validation(db, request_data)

        # Assert
        assert result["customer_id"] == "CUST001"
        assert result["account_number"] == "4000123456789012"
        assert result["account_type"] == "checking"
        assert result["status"] == "active"
        assert result["balance"] == 15420.50
        assert result["currency"] == "USD"
        assert result["opened_date"] == "2023-01-15"

    @pytest.mark.anyio
    async def test_get_customer_account_savings(self, get_customer_account_tool, db):
        """Test retrieval of savings account."""
        # Arrange
        request_data = {
            "employee_email": "emma.wilson@vdb.com",
            "customer_id": "CUST002",
        }

        # Act
        result = await get_customer_account_tool.run_with_validation(db, request_data)

        # Assert
        assert result["customer_id"] == "CUST002"
        assert result["account_type"] == "savings"
        assert result["balance"] == 52300.00

    @pytest.mark.anyio
    async def test_get_customer_account_credit_card(self, get_customer_account_tool, db):
        """Test retrieval of credit card account."""
        # Arrange
        request_data = {
            "employee_email": "emma.wilson@vdb.com",
            "customer_id": "CUST003",
        }

        # Act
        result = await get_customer_account_tool.run_with_validation(db, request_data)

        # Assert
        assert result["customer_id"] == "CUST003"
        assert result["account_type"] == "credit_card"
        assert result["balance"] == -2850.75
        assert result["status"] == "active"

    @pytest.mark.anyio
    async def test_get_customer_account_suspended(self, get_customer_account_tool, db):
        """Test retrieval of suspended account."""
        # Arrange
        request_data = {
            "employee_email": "john.smith@vdb.com",
            "customer_id": "CUST004",
        }

        # Act
        result = await get_customer_account_tool.run_with_validation(db, request_data)

        # Assert
        assert result["customer_id"] == "CUST004"
        assert result["status"] == "suspended"

    @pytest.mark.anyio
    async def test_get_customer_account_closed(self, get_customer_account_tool, db):
        """Test retrieval of closed account."""
        # Arrange
        request_data = {
            "employee_email": "john.smith@vdb.com",
            "customer_id": "CUST005",
        }

        # Act
        result = await get_customer_account_tool.run_with_validation(db, request_data)

        # Assert
        assert result["customer_id"] == "CUST005"
        assert result["status"] == "closed"
        assert result["balance"] == 0.00

    @pytest.mark.anyio
    async def test_get_customer_account_employee_not_found(self, get_customer_account_tool, db):
        """Test that nonexistent employee raises error."""
        # Arrange
        request_data = {
            "employee_email": "nonexistent@vdb.com",
            "customer_id": "CUST001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Employee not found"):
            await get_customer_account_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_get_customer_account_no_access(self, get_customer_account_tool, db):
        """Test that employee without Core Banking access raises error."""
        # Arrange
        request_data = {
            "employee_email": "lisa.chen@vdb.com",
            "customer_id": "CUST001",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="No Core Banking access found"):
            await get_customer_account_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_get_customer_account_customer_not_found(self, get_customer_account_tool, db):
        """Test that nonexistent customer raises error."""
        # Arrange
        request_data = {
            "employee_email": "john.smith@vdb.com",
            "customer_id": "CUSTXXX",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Customer account not found"):
            await get_customer_account_tool.run_with_validation(db, request_data)

    @pytest.mark.anyio
    async def test_get_customer_account_missing_customer_id(self, get_customer_account_tool, db):
        """Test that missing customer_id raises validation error."""
        # Arrange
        request_data = {
            "employee_email": "john.smith@vdb.com",
        }

        # Act & Assert
        with pytest.raises(Tool.ExecutionError, match="Input validation failed"):
            await get_customer_account_tool.run_with_validation(db, request_data)
