"""Tests for get_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.dataverse.tools.get_item import GetItem


class TestGetItem:
    """Test cases for GetItem tool."""

    @pytest.fixture
    def get_item_tool(self):
        """Create GetItem instance."""
        return GetItem()

    @pytest.mark.anyio
    async def test_get_item_by_id_success(self, get_item_tool, db_with_initial_data):
        """Test successful retrieval of item by ID."""
        result = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "id": "a1b2c3d4-1111-4444-8888-111111111111"
            }
        )
        
        assert "item" in result
        assert result["item"]["access_id"] == "a1b2c3d4-1111-4444-8888-111111111111"
        assert result["item"]["contact_email"] == "john.smith@techcorp.com"
        assert result["item"]["status"] == "Active"

    @pytest.mark.anyio
    async def test_get_item_by_filter_success(self, get_item_tool, db_with_initial_data):
        """Test successful retrieval of item by filter."""
        result = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "filter": {"contact_email": "jane.doe@globalinc.com"}
            }
        )
        
        assert "item" in result
        assert result["item"]["access_id"] == "a1b2c3d4-2222-4444-8888-222222222222"
        assert result["item"]["contact_email"] == "jane.doe@globalinc.com"

    @pytest.mark.anyio
    async def test_get_item_with_select(self, get_item_tool, db_with_initial_data):
        """Test retrieval with field selection."""
        result = await get_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "id": "a1b2c3d4-3333-4444-8888-333333333333",
                "$select": "access_id,contact_email,status"
            }
        )
        
        assert "item" in result
        # Selected fields should be present
        assert "access_id" in result["item"]
        assert "contact_email" in result["item"]
        assert "status" in result["item"]
        # Other fields should not be present
        assert "system" not in result["item"]

    @pytest.mark.anyio
    async def test_get_item_not_found_by_id(self, get_item_tool, db_with_initial_data):
        """Test error when item not found by ID."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "ClientPortalAccess",
                    "id": "ACC-99999"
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
                    "table": "ClientPortalAccess",
                    "filter": {"contact_email": "nonexistent@example.com"}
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
                    "id": "ACC-00001"
                }
            )
        
        assert "unknown table" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_item_both_id_and_filter(self, get_item_tool, db_with_initial_data):
        """Test error when both id and filter provided."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "ClientPortalAccess",
                    "id": "ACC-00001",
                    "filter": {"status": "Active"}
                }
            )
        
        assert "cannot provide both" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_item_neither_id_nor_filter(self, get_item_tool, db_with_initial_data):
        """Test error when neither id nor filter provided."""
        with pytest.raises(Exception) as exc_info:
            await get_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "ClientPortalAccess"
                }
            )
        
        assert "either 'id' or 'filter'" in str(exc_info.value).lower()
