"""Tests for AWS IAM tool: Provision Console Access."""

import pytest
from mcp_tools_library.sandbox_neobank_support.main.tools.aws_access_api_provision_console_access import (
    AWSAccessProvisionConsoleTool,
    AWSProvisionInput,
)
from mcp_tools_library.sandbox_neobank_support.main.models import (
    AWSAccess,
    AWSEnvironment,
    AWSAccessLevel,
)


@pytest.mark.anyio
async def test_provision_console_access_success(db):
    """Test successful AWS console access provisioning."""
    tool = AWSAccessProvisionConsoleTool()
    input_data = AWSProvisionInput(
        email="amanda.lee@vdb.com",
        environment=AWSEnvironment.DEVELOPMENT,
        access_level=AWSAccessLevel.POWER_USER,
        is_temporary=False
    )
    
    result = await tool.run(db, input_data)
    
    assert result.aws_access_id.startswith("AWS-")
    assert result.granted_at is not None


@pytest.mark.anyio
async def test_provision_console_access_temporary(db):
    """Test temporary AWS console access provisioning."""
    tool = AWSAccessProvisionConsoleTool()
    input_data = AWSProvisionInput(
        email="maria.garcia@vdb.com",
        environment=AWSEnvironment.PRODUCTION,
        access_level=AWSAccessLevel.READ_ONLY,
        is_temporary=True,
        expires_at="2025-12-24T18:00:00Z"
    )
    
    result = await tool.run(db, input_data)
    
    assert result.aws_access_id.startswith("AWS-")
    
    # Verify temporary access was created
    all_accesses = db.get_all(AWSAccess)
    new_access = [a for a in all_accesses if a.id == result.aws_access_id]
    assert len(new_access) == 1
    assert new_access[0].is_temporary is True
    assert new_access[0].expires_at == "2025-12-24T18:00:00Z"


@pytest.mark.anyio
async def test_provision_console_access_employee_not_found(db):
    """Test AWS access provisioning with non-existent employee."""
    tool = AWSAccessProvisionConsoleTool()
    input_data = AWSProvisionInput(
        email="nonexistent@vdb.com",
        environment=AWSEnvironment.DEVELOPMENT,
        access_level=AWSAccessLevel.POWER_USER
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_provision_console_access_already_has_access(db):
    """Test AWS access provisioning when employee already has access."""
    tool = AWSAccessProvisionConsoleTool()
    # Sarah Jones already has development access
    input_data = AWSProvisionInput(
        email="sarah.jones@vdb.com",
        environment=AWSEnvironment.DEVELOPMENT,
        access_level=AWSAccessLevel.READ_ONLY
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, input_data)
    
    assert "already has active access" in str(exc_info.value).lower()


@pytest.mark.anyio
async def test_provision_console_access_creates_valid_record(db):
    """Test that AWS access provisioning creates a valid record."""
    tool = AWSAccessProvisionConsoleTool()
    input_data = AWSProvisionInput(
        email="robert.anderson@vdb.com",
        environment=AWSEnvironment.STAGING,
        access_level=AWSAccessLevel.ADMIN,
        is_temporary=True,
        expires_at="2025-12-20T18:00:00Z"
    )
    
    result = await tool.run(db, input_data)
    
    # Verify all fields are properly set
    all_accesses = db.get_all(AWSAccess)
    access = [a for a in all_accesses if a.id == result.aws_access_id][0]
    
    assert access.environment == AWSEnvironment.STAGING
    assert access.access_level == AWSAccessLevel.ADMIN
    assert access.granted_by == "system"
    assert access.is_temporary is True
    assert access.expires_at == "2025-12-20T18:00:00Z"
    assert access.is_active is True
    assert access.revoked_at is None
