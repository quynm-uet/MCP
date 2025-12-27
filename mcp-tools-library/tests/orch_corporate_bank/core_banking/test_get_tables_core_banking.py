"""Tests for get_tables tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.core_banking.tools import GetTablesTool


class TestGetTables:
    """Test cases for GetTablesTool."""

    @pytest.fixture
    def get_tables_tool(self):
        """Create GetTablesTool instance."""
        return GetTablesTool()

    @pytest.mark.anyio
    async def test_get_tables_success(self, get_tables_tool, db_with_initial_data):
        """Test successful retrieval of table list."""
        result = await get_tables_tool.run_with_validation(
            db_with_initial_data, {}
        )
        
        assert "tables" in result
        assert isinstance(result["tables"], list)
        assert len(result["tables"]) == 4
        assert "CreditFacilities" in result["tables"]
        assert "FacilityTransactions" in result["tables"]
        assert "PaymentTransactions" in result["tables"]
        assert "ClientPaymentTariffs" in result["tables"]

    @pytest.mark.anyio
    async def test_get_tables_returns_correct_order(self, get_tables_tool, db_with_initial_data):
        """Test that tables are returned in expected order."""
        result = await get_tables_tool.run_with_validation(
            db_with_initial_data, {}
        )
        
        expected_tables = [
            "CreditFacilities",
            "FacilityTransactions",
            "PaymentTransactions",
            "ClientPaymentTariffs"
        ]
        assert result["tables"] == expected_tables

    @pytest.mark.anyio
    async def test_get_tables_idempotent(self, get_tables_tool, db_with_initial_data):
        """Test that calling get_tables multiple times returns same result."""
        result1 = await get_tables_tool.run_with_validation(
            db_with_initial_data, {}
        )
        result2 = await get_tables_tool.run_with_validation(
            db_with_initial_data, {}
        )
        
        assert result1 == result2
