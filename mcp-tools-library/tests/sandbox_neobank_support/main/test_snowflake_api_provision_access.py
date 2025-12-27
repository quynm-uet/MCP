"""Tests for Snowflake Data Warehouse - Provision Access Tool."""

import pytest
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.snowflake_api_provision_access import (
    SnowflakeProvisionAccessTool,
    SnowflakeProvisionAccessInput,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


@pytest.mark.anyio
async def test_provision_snowflake_access_analyst(db: InMemoryDatabase):
    """Test provisioning Snowflake analyst access."""
    tool = SnowflakeProvisionAccessTool()
    request = SnowflakeProvisionAccessInput(
        email="david.kim@vdb.com",
        warehouse_role="analyst"
    )
    
    result = await tool.run(db, request)
    
    assert result.snowflake_access_id.startswith("SNF-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_snowflake_access_with_database(db: InMemoryDatabase):
    """Test provisioning Snowflake access with specific database."""
    tool = SnowflakeProvisionAccessTool()
    request = SnowflakeProvisionAccessInput(
        email="jane.doe@vdb.com",
        warehouse_role="data_engineer",
        database_name="CUSTOMER_DATA"
    )
    
    result = await tool.run(db, request)
    
    assert result.snowflake_access_id.startswith("SNF-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_snowflake_access_temporary(db: InMemoryDatabase):
    """Test provisioning temporary Snowflake access."""
    tool = SnowflakeProvisionAccessTool()
    request = SnowflakeProvisionAccessInput(
        email="emma.wilson@vdb.com",
        warehouse_role="analyst",
        is_temporary=True,
        expires_at="2025-12-25T00:00:00+00:00"
    )
    
    result = await tool.run(db, request)
    
    assert result.snowflake_access_id.startswith("SNF-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_snowflake_access_employee_not_found(db: InMemoryDatabase):
    """Test provisioning Snowflake access for non-existent employee."""
    tool = SnowflakeProvisionAccessTool()
    request = SnowflakeProvisionAccessInput(
        email="nonexistent@vdb.com",
        warehouse_role="analyst"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_snowflake_access_duplicate(db: InMemoryDatabase):
    """Test provisioning duplicate Snowflake access."""
    tool = SnowflakeProvisionAccessTool()
    request = SnowflakeProvisionAccessInput(
        email="john.smith@vdb.com",
        warehouse_role="analyst",
        database_name="CUSTOMER_DATA"
    )
    
    # First provision should succeed
    await tool.run(db, request)
    
    # Second provision with same role and database should fail
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "already has active" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_snowflake_access_different_database(db: InMemoryDatabase):
    """Test provisioning access to different database for same role."""
    tool = SnowflakeProvisionAccessTool()
    
    # First provision for CUSTOMER_DATA
    request1 = SnowflakeProvisionAccessInput(
        email="john.smith@vdb.com",
        warehouse_role="analyst",
        database_name="CUSTOMER_DATA"
    )
    result1 = await tool.run(db, request1)
    assert result1.snowflake_access_id.startswith("SNF-")
    
    # Second provision for ANALYTICS should succeed (different database)
    request2 = SnowflakeProvisionAccessInput(
        email="john.smith@vdb.com",
        warehouse_role="analyst",
        database_name="ANALYTICS"
    )
    result2 = await tool.run(db, request2)
    assert result2.snowflake_access_id.startswith("SNF-")
    assert result2.snowflake_access_id != result1.snowflake_access_id
