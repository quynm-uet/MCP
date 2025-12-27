"""Tests for get_items tool with OData filters."""

import pytest
from mcp_tools_library.orch_corporate_bank.dataverse.tools.get_items import GetItems


class TestGetItems:
    """Test cases for GetItems tool with OData filtering."""

    @pytest.fixture
    def get_items_tool(self):
        """Create GetItems instance."""
        return GetItems()

    @pytest.mark.anyio
    async def test_get_items_no_filter(self, get_items_tool, db_with_initial_data):
        """Test retrieval of all items without filter."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {"table": "ClientPortalAccess"}
        )
        
        assert "items" in result
        assert isinstance(result["items"], list)
        assert len(result["items"]) == 10  # All access records

    @pytest.mark.anyio
    async def test_get_items_filter_eq(self, get_items_tool, db_with_initial_data):
        """Test OData filter with eq operator."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$filter": "status eq 'Active'"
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
                "table": "ClientPortalAccess",
                "$filter": "status eq 'Active' and system eq 'CoreBanking'"
            }
        )
        
        assert "items" in result
        for item in result["items"]:
            assert item["status"] == "Active"
            assert item["system"] == "CoreBanking"

    @pytest.mark.anyio
    async def test_get_items_filter_revoked_status(self, get_items_tool, db_with_initial_data):
        """Test filtering by revoked status."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$filter": "status eq 'Revoked'"
            }
        )
        
        assert "items" in result
        assert len(result["items"]) > 0
        for item in result["items"]:
            assert item["status"] == "Revoked"

    @pytest.mark.anyio
    async def test_get_items_with_select(self, get_items_tool, db_with_initial_data):
        """Test retrieval with field selection."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$select": "access_id,contact_email,status",
                "$top": 5
            }
        )
        
        assert "items" in result
        assert len(result["items"]) == 5
        for item in result["items"]:
            # Primary key always included
            assert "access_id" in item
            assert "contact_email" in item
            assert "status" in item
            # Fields not selected should not be present
            assert "system" not in item

    @pytest.mark.anyio
    async def test_get_items_with_orderby_asc(self, get_items_tool, db_with_initial_data):
        """Test retrieval with ascending order."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$orderby": "contact_email asc",
                "$top": 3
            }
        )
        
        assert "items" in result
        assert len(result["items"]) == 3
        # Check ascending order
        emails = [item["contact_email"] for item in result["items"]]
        assert emails == sorted(emails)

    @pytest.mark.anyio
    async def test_get_items_with_orderby_desc(self, get_items_tool, db_with_initial_data):
        """Test retrieval with descending order."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$orderby": "granted_at desc",
                "$top": 3
            }
        )
        
        assert "items" in result
        assert len(result["items"]) == 3
        # Check descending order
        dates = [item["granted_at"] for item in result["items"]]
        assert dates == sorted(dates, reverse=True)

    @pytest.mark.anyio
    async def test_get_items_with_top(self, get_items_tool, db_with_initial_data):
        """Test retrieval with top limit."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$top": 5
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
                "table": "ClientPortalAccess",
                "$top": 5
            }
        )
        
        # Get second page
        result2 = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$top": 5,
                "$skip": 5
            }
        )
        
        # Items should be different
        ids1 = [item["access_id"] for item in result1["items"]]
        ids2 = [item["access_id"] for item in result2["items"]]
        assert len(set(ids1) & set(ids2)) == 0  # No overlap

    @pytest.mark.anyio
    async def test_get_items_combined_parameters(self, get_items_tool, db_with_initial_data):
        """Test with combined filter, select, orderby, and top."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$filter": "status eq 'Active'",
                "$select": "access_id,contact_email,system",
                "$orderby": "contact_email asc",
                "$top": 3
            }
        )
        
        assert "items" in result
        assert len(result["items"]) <= 3
        for item in result["items"]:
            assert "access_id" in item
            assert "contact_email" in item
            assert "system" in item
            assert "access_level" not in item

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
                    "table": "ClientPortalAccess",
                    "$filter": "invalid odata syntax &*("
                }
            )
        
        assert "invalid" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_get_items_filter_by_system(self, get_items_tool, db_with_initial_data):
        """Test filtering by system type."""
        result = await get_items_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "$filter": "system eq 'Reporting'"
            }
        )
        
        assert "items" in result
        for item in result["items"]:
            assert item["system"] == "Reporting"
