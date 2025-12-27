"""Tests for update_item tool."""

import pytest
from mcp_tools_library.orch_corporate_bank.dataverse.tools.update_item import UpdateItem


class TestUpdateItem:
    """Test cases for UpdateItem tool."""

    @pytest.fixture
    def update_item_tool(self):
        """Create UpdateItem instance."""
        return UpdateItem()

    @pytest.mark.anyio
    async def test_update_item_by_id(self, update_item_tool, db_with_initial_data):
        """Test updating an item by ID."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "id": "a1b2c3d4-1111-4444-8888-111111111111",
                "item": {
                    "contact_email": "updated.email@example.com",
                    "contact_phone": "+1-555-9999"
                }
            }
        )
        
        assert result["success"] is True

    @pytest.mark.anyio
    async def test_update_item_by_filter(self, update_item_tool, db_with_initial_data):
        """Test updating an item by filter."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "filter": {
                    "contact_email": "john.smith@techcorp.com"
                },
                "item": {
                    "contact_phone": "+1-555-1111"
                }
            }
        )
        
        assert result["success"] is True

    @pytest.mark.anyio
    async def test_update_item_partial_fields(self, update_item_tool, db_with_initial_data):
        """Test partial field updates."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "id": "a1b2c3d4-2222-4444-8888-222222222222",
                "item": {
                    "contact_phone": "+1-555-8888"
                }
            }
        )
        
        assert result["success"] is True

    @pytest.mark.anyio
    async def test_update_status_to_revoked(self, update_item_tool, db_with_initial_data):
        """Test updating status to Revoked."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "id": "a1b2c3d4-3333-4444-8888-333333333333",
                "item": {
                    "status": "Revoked"
                }
            }
        )
        
        assert result["success"] is True

    @pytest.mark.anyio
    async def test_update_access_level(self, update_item_tool, db_with_initial_data):
        """Test updating access level."""
        result = await update_item_tool.run_with_validation(
            db_with_initial_data,
            {
                "table": "ClientPortalAccess",
                "id": "a1b2c3d4-4444-4444-8888-444444444444",
                "item": {
                    "access_level": "Limited"
                }
            }
        )
        
        assert result["success"] is True

    @pytest.mark.anyio
    async def test_update_item_not_found_by_id(self, update_item_tool, db_with_initial_data):
        """Test error when item not found by ID."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "ClientPortalAccess",
                    "id": "nonexistent-id",
                    "item": {
                        "contact_email": "test@example.com"
                    }
                }
            )
        
        assert "not found" in str(exc_info.value).lower() or "no item found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_item_not_found_by_filter(self, update_item_tool, db_with_initial_data):
        """Test error when item not found by filter."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "ClientPortalAccess",
                    "filter": {
                        "contact_email": "nonexistent@example.com"
                    },
                    "item": {
                        "status": "Active"
                    }
                }
            )
        
        assert "not found" in str(exc_info.value).lower() or "no item found" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_item_invalid_table(self, update_item_tool, db_with_initial_data):
        """Test error with invalid table name."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "InvalidTable",
                    "id": "some-id",
                    "item": {
                        "field": "value"
                    }
                }
            )
        
        assert "unknown table" in str(exc_info.value).lower()

    @pytest.mark.anyio
    async def test_update_item_validation_error(self, update_item_tool, db_with_initial_data):
        """Test error with invalid field value."""
        with pytest.raises(Exception) as exc_info:
            await update_item_tool.run_with_validation(
                db_with_initial_data,
                {
                    "table": "ClientPortalAccess",
                    "id": "a1b2c3d4-1111-4444-8888-111111111111",
                    "item": {
                        "status": "InvalidStatus"
                    }
                }
            )
        
        # Should fail validation for invalid enum value
        assert "validation" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower()
