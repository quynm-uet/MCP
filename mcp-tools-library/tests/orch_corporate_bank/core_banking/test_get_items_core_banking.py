"""Tests for get_items tool with OData filters."""

import pytest
from mcp_tools_library.orch_corporate_bank.core_banking.tools import GetItemsTool


class TestGetItems:
    """Test cases for GetItemsTool with OData filtering."""

    @pytest.fixture
    def get_items_tool(self):
        """Create GetItemsTool instance."""
        return GetItemsTool()

    @pytest.mark.anyio
    async def test_get_items_no_filter(self, get_items_tool, db_with_initial_data):
        """Test retrieval of all items without filter."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {"table": "CreditFacilities"}
        )
        
        assert "items" in result
        assert isinstance(result["items"], list)
        assert len(result["items"]) == 12  # All credit facilities

    @pytest.mark.anyio
    async def test_get_items_filter_eq(self, get_items_tool, db_with_initial_data):
        """Test OData filter with eq operator."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "filter": "status eq 'Active'"
            }
        )
        
        assert "items" in result
        assert len(result["items"]) > 0
        for item in result["items"]:
            assert item["status"] == "Active"

    @pytest.mark.anyio
    async def test_get_items_filter_and(self, get_items_tool, db_with_initial_data):
        """Test OData filter with and operator."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "filter": "status eq 'Active' and currency eq 'USD'"
            }
        )
        
        assert "items" in result
        for item in result["items"]:
            assert item["status"] == "Active"
            assert item["currency"] == "USD"

    @pytest.mark.anyio
    async def test_get_items_filter_gt(self, get_items_tool, db_with_initial_data):
        """Test OData filter with gt operator."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "filter": "committed_amount gt 30000000"
            }
        )
        
        assert "items" in result
        for item in result["items"]:
            assert item["committed_amount"] > 30000000

    @pytest.mark.anyio
    async def test_get_items_filter_lt(self, get_items_tool, db_with_initial_data):
        """Test OData filter with lt operator."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "filter": "committed_amount lt 15000000"
            }
        )
        
        assert "items" in result
        for item in result["items"]:
            assert item["committed_amount"] < 15000000

    @pytest.mark.anyio
    async def test_get_items_with_select(self, get_items_tool, db_with_initial_data):
        """Test retrieval with field selection."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "select": "facility_id,account_id,committed_amount",
                "top": 5
            }
        )
        
        assert "items" in result
        assert len(result["items"]) == 5
        for item in result["items"]:
            # Primary key always included
            assert "facility_id" in item
            assert "account_id" in item
            assert "committed_amount" in item
            # Fields not selected should not be present
            assert "facility_type" not in item

    @pytest.mark.anyio
    async def test_get_items_with_orderby_asc(self, get_items_tool, db_with_initial_data):
        """Test retrieval with ascending order."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "orderby": "committed_amount asc",
                "top": 3
            }
        )
        
        assert "items" in result
        assert len(result["items"]) == 3
        # Check ascending order
        amounts = [item["committed_amount"] for item in result["items"]]
        assert amounts == sorted(amounts)

    @pytest.mark.anyio
    async def test_get_items_with_orderby_desc(self, get_items_tool, db_with_initial_data):
        """Test retrieval with descending order."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "orderby": "committed_amount desc",
                "top": 3
            }
        )
        
        assert "items" in result
        assert len(result["items"]) == 3
        # Check descending order
        amounts = [item["committed_amount"] for item in result["items"]]
        assert amounts == sorted(amounts, reverse=True)

    @pytest.mark.anyio
    async def test_get_items_with_top(self, get_items_tool, db_with_initial_data):
        """Test retrieval with top limit."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "top": 5
            }
        )
        
        assert "items" in result
        assert len(result["items"]) == 5

    @pytest.mark.anyio
    async def test_get_items_with_skip(self, get_items_tool, db_with_initial_data):
        """Test retrieval with skip for pagination."""
        # Get first page
        result1 = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "top": 5
            }
        )
        
        # Get second page
        result2 = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "top": 5,
                "skip": 5
            }
        )
        
        # Items should be different
        ids1 = [item["facility_id"] for item in result1["items"]]
        ids2 = [item["facility_id"] for item in result2["items"]]
        assert len(set(ids1) & set(ids2)) == 0  # No overlap

    @pytest.mark.anyio
    async def test_get_items_combined_parameters(self, get_items_tool, db_with_initial_data):
        """Test with combined filter, select, orderby, and top."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "filter": "status eq 'Active'",
                "select": "facility_id,committed_amount,currency",
                "orderby": "committed_amount desc",
                "top": 3
            }
        )
        
        assert "items" in result
        assert len(result["items"]) <= 3
        for item in result["items"]:
            assert "facility_id" in item
            assert "committed_amount" in item
            assert "currency" in item
            assert "facility_type" not in item

    @pytest.mark.anyio
    async def test_get_items_invalid_table(self, get_items_tool, db_with_initial_data):
        """Test error with invalid table name."""
        with pytest.raises(Exception) as exc_info:
            await get_items_tool.run_with_validation(
                db_with_initial_data,
                {"table": "InvalidTable"}
            )
        
        assert "invalid table" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_items_invalid_odata_syntax(self, get_items_tool, db_with_initial_data):
        """Test error with invalid OData filter syntax."""
        with pytest.raises(Exception) as exc_info:
            await get_items_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "filter": "invalid odata syntax &*("
                }
            )
        
        assert "invalid" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_items_payment_transactions_by_type(self, get_items_tool, db_with_initial_data):
        """Test filtering payment transactions by type."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "PaymentTransactions",
                "filter": "transaction_type eq 'outgoing'"
            }
        )
        
        assert "items" in result
        for item in result["items"]:
            assert item["transaction_type"] == "outgoing"
