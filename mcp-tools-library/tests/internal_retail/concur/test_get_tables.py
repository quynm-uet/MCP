"""Tests for the GetTables tool."""

import pytest

from mcp_tools_library.internal_retail.concur.tools.get_tables import GetTables, GetTablesInput


class TestGetTables:
    """Test cases for the GetTables tool."""

    @pytest.fixture
    def tool(self):
        """Create an instance of GetTables."""
        return GetTables()

    @pytest.mark.anyio
    async def test_get_tables_success(self, tool, db_fixture):
        """Test successfully retrieving the list of tables."""
        # Arrange
        request = GetTablesInput()

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        assert "tables" in result
        assert isinstance(result["tables"], list)
        assert len(result["tables"]) == 11
        assert "Users" in result["tables"]
        assert "TravelRequests" in result["tables"]
        assert "CorporateCardTransactions" in result["tables"]
        assert "CardTransactionDisputes" in result["tables"]
        assert "ExpenseItems" in result["tables"]
        assert "ExpenseReports" in result["tables"]
        assert "ExpenseLines" in result["tables"]
        assert "Receipts" in result["tables"]
        assert "CostCenters" in result["tables"]
        assert "Projects" in result["tables"]
        assert "ReportExports" in result["tables"]

    @pytest.mark.anyio
    async def test_get_tables_returns_correct_order(self, tool, db_fixture):
        """Test that tables are returned in the expected order."""
        # Arrange
        request = GetTablesInput()

        # Act
        result = await tool.run_with_validation(db_fixture, request)

        # Assert
        expected_tables = [
            "Users",
            "TravelRequests",
            "CorporateCardTransactions",
            "CardTransactionDisputes",
            "ExpenseItems",
            "ExpenseReports",
            "ExpenseLines",
            "Receipts",
            "CostCenters",
            "Projects",
            "ReportExports"
        ]
        assert result["tables"] == expected_tables

    @pytest.mark.anyio
    async def test_input_validation(self):
        """Test input validation for GetTables."""
        # GetTablesInput has no required fields, so just verify it can be instantiated
        input_model = GetTablesInput()
        assert input_model is not None

    @pytest.mark.anyio
    async def test_tool_properties(self, tool):
        """Test tool properties are correctly defined."""
        # Assert
        assert tool.name == "get_tables"
        assert tool.description is not None
        assert "tables" in tool.description.lower() or "concur" in tool.description.lower()
        assert tool.request_model == GetTablesInput
        assert tool.output_model.__name__ == "GetTablesOutput"
