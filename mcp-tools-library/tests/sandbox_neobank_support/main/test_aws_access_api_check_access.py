"""Tests for AWS IAM tool: Check Access."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.aws_access_api_check_access import (
    AWSAccessCheckAccessTool,
    AWSCheckAccessInput,
)


@pytest.mark.anyio
async def test_check_access_multiple_environments(db):
    """Test checking AWS access for employee with multiple environments."""
    tool = AWSAccessCheckAccessTool()
    # Sarah Jones has development, staging, and production access
    input_data = AWSCheckAccessInput(email="sarah.jones@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.access_records) == 3
    envs = [r.environment.value for r in result.access_records]
    assert "development" in envs
    assert "staging" in envs
    assert "production" in envs


@pytest.mark.anyio
async def test_check_access_single_environment(db):
    """Test checking AWS access for employee with single environment."""
    tool = AWSAccessCheckAccessTool()
    # John Smith has only development access
    input_data = AWSCheckAccessInput(email="john.smith@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.access_records) == 1
    assert result.access_records[0].environment.value == "development"


@pytest.mark.anyio
async def test_check_access_no_access(db):
    """Test checking AWS access for employee with no access."""
    tool = AWSAccessCheckAccessTool()
    # Maria Garcia has no AWS access
    input_data = AWSCheckAccessInput(email="maria.garcia@vdb.com")
    
    result = await tool.run(db, input_data)
    
    assert len(result.access_records) == 0


@pytest.mark.anyio
async def test_check_access_employee_not_found(db):
    """Test checking AWS access for non-existent employee."""
    tool = AWSAccessCheckAccessTool()
    input_data = AWSCheckAccessInput(email="nonexistent@vdb.com")
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_check_access_temporary_access(db):
    """Test checking temporary AWS access."""
    tool = AWSAccessCheckAccessTool()
    # Emma Wilson has temporary production access
    input_data = AWSCheckAccessInput(email="emma.wilson@vdb.com")
    
    result = await tool.run(db, input_data)
    
    # Find production access
    prod_access = [r for r in result.access_records if r.environment.value == "production"]
    assert len(prod_access) == 1
    assert prod_access[0].is_temporary is True
    assert prod_access[0].expires_at is not None
