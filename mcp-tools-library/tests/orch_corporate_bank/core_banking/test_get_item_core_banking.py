"""Tests for get_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.core_banking.tools import GetItemTool


class TestGetItem:
    """Test cases for GetItemTool."""

    @pytest.fixture
    def get_item_tool(self):
        """Create GetItemTool instance."""
        return GetItemTool()

    @pytest.mark.anyio
    async def test_get_item_by_id_success(self, get_item_tool, db_with_initial_data):
        """Test successful retrieval of item by ID."""
        result = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "id": "FAC-00123"
            }
        )
        
        assert "item" in result
        assert result["item"]["facility_id"] == "FAC-00123"
        assert result["item"]["account_id"] == "ACC-00123"
        assert result["item"]["facility_type"] == "Revolving Credit Facility"

    @pytest.mark.anyio
    async def test_get_item_by_filter_success(self, get_item_tool, db_with_initial_data):
        """Test successful retrieval of item by filter."""
        result = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "filter": {
                    "account_id": "ACC-00456",
                    "status": "Active"
                }
            }
        )
        
        assert "item" in result
        assert result["item"]["facility_id"] == "FAC-00456"
        assert result["item"]["account_id"] == "ACC-00456"

    @pytest.mark.anyio
    async def test_get_item_with_select(self, get_item_tool, db_with_initial_data):
        """Test retrieval with field selection."""
        result = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "id": "FAC-00123",
                "select": ["account_id", "committed_amount", "currency"]
            }
        )
        
        assert "item" in result
        # Primary key is always included
        assert "facility_id" in result["item"]
        assert "account_id" in result["item"]
        assert "committed_amount" in result["item"]
        assert "currency" in result["item"]
        # Fields not selected should not be present
        assert "facility_type" not in result["item"]
        assert "status" not in result["item"]

    @pytest.mark.anyio
    async def test_get_item_not_found_by_id(self, get_item_tool, db_with_initial_data):
        """Test error when item not found by ID."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "id": "FAC-99999"
                }
            )
        
        assert "no item found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_item_not_found_by_filter(self, get_item_tool, db_with_initial_data):
        """Test error when item not found by filter."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "filter": {
                        "account_id": "ACC-99999",
                        "status": "Active"
                    }
                }
            )
        
        assert "no item found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_item_invalid_table(self, get_item_tool, db_with_initial_data):
        """Test error with invalid table name."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "InvalidTable",
                    "id": "FAC-00123"
                }
            )
        
        assert "invalid table" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_item_both_id_and_filter(self, get_item_tool, db_with_initial_data):
        """Test error when both id and filter provided."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "id": "FAC-00123",
                    "filter": {"account_id": "ACC-00123"}
                }
            )
        
        assert "either" in str(exc_info.value).lower() and "not both" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_item_neither_id_nor_filter(self, get_item_tool, db_with_initial_data):
        """Test error when neither id nor filter provided."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities"
                }
            )
        
        assert "must be provided" in str(exc_info.value).lower()
