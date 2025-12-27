"""Tests for AWS IAM tool: Revoke Access."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.aws_access_api_revoke_access import (
    AWSAccessRevokeAccessTool,
    AWSRevokeAccessInput,
)
from mcp_tools_library.sandbox_neobank_support.main.models import (
    AWSAccess,
    AWSEnvironment,
)


@pytest.mark.anyio
async def test_revoke_access_success(db):
    """Test successful AWS access revocation."""
    tool = AWSAccessRevokeAccessTool()
    # Sarah Jones has development access
    input_data = AWSRevokeAccessInput(
        email="sarah.jones@vdb.com",
        environment=AWSEnvironment.DEVELOPMENT
    )
    
    result = await tool.run(db, input_data)
    
    assert result.revoked is True
    assert result.revoked_at is not None


@pytest.mark.anyio
async def test_revoke_access_no_active_access(db):
    """Test revoking AWS access when no active access exists."""
    tool = AWSAccessRevokeAccessTool()
    # Maria Garcia has no AWS access
    input_data = AWSRevokeAccessInput(
        email="maria.garcia@vdb.com",
        environment=AWSEnvironment.STAGING
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "no active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_access_environment_not_found(db):
    """Test revoking AWS access for environment employee doesn't have."""
    tool = AWSAccessRevokeAccessTool()
    # Maria Garcia has no AWS access at all
    input_data = AWSRevokeAccessInput(
        email="maria.garcia@vdb.com",
        environment=AWSEnvironment.PRODUCTION
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "no active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_access_employee_not_found(db):
    """Test revoking AWS access for non-existent employee."""
    tool = AWSAccessRevokeAccessTool()
    input_data = AWSRevokeAccessInput(
        email="nonexistent@vdb.com",
        environment=AWSEnvironment.DEVELOPMENT
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_revoke_access_idempotent(db):
    """Test that revoke_access handles already revoked access gracefully."""
    tool = AWSAccessRevokeAccessTool()
    # Alex Taylor has already revoked staging access
    input_data = AWSRevokeAccessInput(
        email="alex.taylor@vdb.com",
        environment=AWSEnvironment.STAGING
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "no active access" in str(exc_info.value).lower()
