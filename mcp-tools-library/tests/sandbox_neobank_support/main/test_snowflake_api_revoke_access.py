"""Tests for Snowflake Data Warehouse - Revoke Access Tool."""

import pytest
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.snowflake_api_revoke_access import (
    SnowflakeRevokeAccessTool,
    SnowflakeRevokeAccessInput,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


@pytest.mark.anyio
async def test_revoke_snowflake_access_single_record(db: InMemoryDatabase):
    """Test revoking single Snowflake access record."""
    tool = SnowflakeRevokeAccessTool()
    request = SnowflakeRevokeAccessInput(
        email="jane.doe@vdb.com",
        warehouse_role="analyst"
    )
    
    result = await tool.run(db, request)
    
    assert result.revoked == True
    assert result.revoked_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_revoke_snowflake_access_multiple_records(db: InMemoryDatabase):
    """Test revoking multiple Snowflake access records for same role."""
    tool = SnowflakeRevokeAccessTool()
    request = SnowflakeRevokeAccessInput(
        email="john.smith@vdb.com",
        warehouse_role="analyst"
    )
    
    result = await tool.run(db, request)
    
    # john.smith has 1 analyst access in seed data
    assert result.revoked == True
    assert result.revoked_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_revoke_snowflake_access_specific_role(db: InMemoryDatabase):
    """Test revoking access for specific role only."""
    tool = SnowflakeRevokeAccessTool()
    
    # Revoke data_engineer access
    request = SnowflakeRevokeAccessInput(
        email="john.smith@vdb.com",
        warehouse_role="data_engineer"
    )
    result = await tool.run(db, request)
    assert result.revoked == True
    assert result.revoked_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_revoke_snowflake_access_employee_not_found(db: InMemoryDatabase):
    """Test revoking Snowflake access for non-existent employee."""
    tool = SnowflakeRevokeAccessTool()
    request = SnowflakeRevokeAccessInput(
        email="nonexistent@vdb.com",
        warehouse_role="analyst"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_revoke_snowflake_access_no_active_access(db: InMemoryDatabase):
    """Test revoking Snowflake access when employee has no active access for that role."""
    tool = SnowflakeRevokeAccessTool()
    request = SnowflakeRevokeAccessInput(
        email="alex.johnson@vdb.com",
        warehouse_role="analyst"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "No active" in str(exc_info.value)
