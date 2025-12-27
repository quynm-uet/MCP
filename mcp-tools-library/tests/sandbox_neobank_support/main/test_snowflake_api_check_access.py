"""Tests for Snowflake Data Warehouse - Check Access Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.snowflake_api_check_access import (
    SnowflakeCheckAccessTool,
    SnowflakeCheckAccessInput,
)


@pytest.mark.anyio
async def test_check_snowflake_access_with_multiple_records(db: InMemoryDatabase):
    """Test checking Snowflake access for employee with multiple access records."""
    tool = SnowflakeCheckAccessTool()
    request = SnowflakeCheckAccessInput(
        email="john.smith@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert len(result.access_records) == 2
    # Verify analyst access
    analyst_records = [r for r in result.access_records if r.warehouse_role == "analyst"]
    assert len(analyst_records) == 1
    assert analyst_records[0].database_name is None
    assert analyst_records[0].is_temporary is False
    # Verify data_engineer access
    dev_records = [r for r in result.access_records if r.warehouse_role == "data_engineer"]
    assert len(dev_records) == 1
    assert dev_records[0].database_name == "CUSTOMER_DATA"


@pytest.mark.anyio
async def test_check_snowflake_access_single_record(db: InMemoryDatabase):
    """Test checking Snowflake access for employee with single access record."""
    tool = SnowflakeCheckAccessTool()
    request = SnowflakeCheckAccessInput(
        email="jane.doe@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert len(result.access_records) == 1
    assert result.access_records[0].warehouse_role == "analyst"
    assert result.access_records[0].database_name == "ANALYTICS"
    assert result.access_records[0].is_temporary is False


@pytest.mark.anyio
async def test_check_snowflake_access_temporary(db: InMemoryDatabase):
    """Test checking temporary Snowflake access."""
    tool = SnowflakeCheckAccessTool()
    request = SnowflakeCheckAccessInput(
        email="emma.wilson@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert len(result.access_records) == 1
    assert result.access_records[0].warehouse_role == "analyst"
    assert result.access_records[0].is_temporary is True
    assert result.access_records[0].expires_at is not None


@pytest.mark.anyio
async def test_check_snowflake_access_no_access(db: InMemoryDatabase):
    """Test checking Snowflake access for employee without access."""
    tool = SnowflakeCheckAccessTool()
    request = SnowflakeCheckAccessInput(
        email="alex.johnson@vdb.com"
    )
    
    result = await tool.run(db, request)
    
    assert len(result.access_records) == 0


@pytest.mark.anyio
async def test_check_snowflake_access_employee_not_found(db: InMemoryDatabase):
    """Test checking Snowflake access for non-existent employee."""
    tool = SnowflakeCheckAccessTool()
    request = SnowflakeCheckAccessInput(
        email="nonexistent@vdb.com"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)
