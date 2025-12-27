"""Tests for update_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.core_banking.tools import UpdateItemTool, GetItemTool


class TestUpdateItem:
    """Test cases for UpdateItemTool."""

    @pytest.fixture
    def update_item_tool(self):
        """Create UpdateItemTool instance."""
        return UpdateItemTool()

    @pytest.fixture
    def get_item_tool(self):
        """Create GetItemTool instance for verification."""
        return GetItemTool()

    @pytest.mark.anyio
    async def test_update_item_by_id_success(self, update_item_tool, get_item_tool, db_with_initial_data):
        """Test successful update of item by ID."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "id": "FAC-00123",
                "item": {
                    "currency": "EUR",
                    "updated_at": "2025-12-10T12:00:00Z"
                }
            }
        )
        
        assert result["success"] is True
        
        # Verify the update
        item = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {"table": "CreditFacilities", "id": "FAC-00123"}
        )
        assert item["item"]["currency"] == "EUR"
        assert item["item"]["updated_at"] == "2025-12-10T12:00:00Z"

    @pytest.mark.anyio
    async def test_update_item_by_filter_success(self, update_item_tool, get_item_tool, db_with_initial_data):
        """Test successful update of item by filter."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "filter": {"facility_id": "FAC-00456"},
                "item": {
                    "status": "Renewal In Progress",
                    "renewal_flag": True
                }
            }
        )
        
        assert result["success"] is True
        
        # Verify the update
        item = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {"table": "CreditFacilities", "id": "FAC-00456"}
        )
        assert item["item"]["status"] == "Renewal In Progress"
        assert item["item"]["renewal_flag"] is True

    @pytest.mark.anyio
    async def test_update_item_partial_fields(self, update_item_tool, get_item_tool, db_with_initial_data):
        """Test partial update of item fields."""
        # Get original values
        original = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {"table": "CreditFacilities", "id": "FAC-00789"}
        )
        original_committed = original["item"]["committed_amount"]
        
        # Update only status
        await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "CreditFacilities",
                "id": "FAC-00789",
                "item": {"status": "Suspended"}
            }
        )
        
        # Verify status changed but committed_amount unchanged
        updated = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {"table": "CreditFacilities", "id": "FAC-00789"}
        )
        assert updated["item"]["status"] == "Suspended"
        assert updated["item"]["committed_amount"] == original_committed

    @pytest.mark.anyio
    async def test_update_item_not_found_by_id(self, update_item_tool, db_with_initial_data):
        """Test error when item not found by ID."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "id": "FAC-99999",
                    "item": {"status": "Active"}
                }
            )
        
        assert "no item found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_item_not_found_by_filter(self, update_item_tool, db_with_initial_data):
        """Test error when item not found by filter."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "filter": {"facility_id": "FAC-99999"},
                    "item": {"status": "Active"}
                }
            )
        
        assert "no item found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_item_invalid_table(self, update_item_tool, db_with_initial_data):
        """Test error with invalid table name."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "InvalidTable",
                    "id": "FAC-00123",
                    "item": {"status": "Active"}
                }
            )
        
        assert "invalid table" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_item_both_id_and_filter(self, update_item_tool, db_with_initial_data):
        """Test error when both id and filter provided."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "id": "FAC-00123",
                    "filter": {"facility_id": "FAC-00123"},
                    "item": {"status": "Active"}
                }
            )
        
        assert "either" in str(exc_info.value).lower() and "not both" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_item_neither_id_nor_filter(self, update_item_tool, db_with_initial_data):
        """Test error when neither id nor filter provided."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "CreditFacilities",
                    "item": {"status": "Active"}
                }
            )
        
        assert "must be provided" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_payment_tariff(self, update_item_tool, get_item_tool, db_with_initial_data):
        """Test updating payment tariff."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPaymentTariffs",
                "id": "TAR-00001",
                "item": {
                    "tariff_fixed_usd": 30.0,
                    "notes": "Updated pricing"
                }
            }
        )
        
        assert result["success"] is True
        
        # Verify the update
        item = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {"table": "ClientPaymentTariffs", "id": "TAR-00001"}
        )
        assert item["item"]["tariff_fixed_usd"] == 30.0
        assert item["item"]["notes"] == "Updated pricing"
