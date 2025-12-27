"""Tests for GitHub Enterprise - Provision Repository Access Tool."""

import pytest
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.github_api_provision_repository_access import (
    GitHubProvisionRepositoryAccessTool,
    GitHubProvisionRepositoryAccessInput,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


@pytest.mark.anyio
async def test_provision_github_access_read(db: InMemoryDatabase):
    """Test successfully provisioning GitHub read access."""
    tool = GitHubProvisionRepositoryAccessTool()
    request = GitHubProvisionRepositoryAccessInput(
        email="emma.wilson@vdb.com",
        repository_name="velocity-core-api",
        access_level="read"
    )
    
    result = await tool.run(db, request)
    
    assert result.github_access_id.startswith("GHA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_github_access_write(db: InMemoryDatabase):
    """Test provisioning GitHub write access."""
    tool = GitHubProvisionRepositoryAccessTool()
    request = GitHubProvisionRepositoryAccessInput(
        email="alex.taylor@vdb.com",
        repository_name="velocity-web-app",
        access_level="write"
    )
    
    result = await tool.run(db, request)
    
    assert result.github_access_id.startswith("GHA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_github_access_admin(db: InMemoryDatabase):
    """Test provisioning GitHub admin access."""
    tool = GitHubProvisionRepositoryAccessTool()
    request = GitHubProvisionRepositoryAccessInput(
        email="jennifer.brown@vdb.com",
        repository_name="velocity-data-pipeline",
        access_level="admin"
    )
    
    result = await tool.run(db, request)
    
    assert result.github_access_id.startswith("GHA-")
    assert result.granted_at == FIXED_CURRENT_TIME.isoformat()


@pytest.mark.anyio
async def test_provision_github_access_employee_not_found(db: InMemoryDatabase):
    """Test provisioning GitHub access for non-existent employee."""
    tool = GitHubProvisionRepositoryAccessTool()
    request = GitHubProvisionRepositoryAccessInput(
        email="nonexistent@vdb.com",
        repository_name="velocity-core-api",
        access_level="read"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_github_access_duplicate(db: InMemoryDatabase):
    """Test provisioning duplicate GitHub access."""
    tool = GitHubProvisionRepositoryAccessTool()
    request = GitHubProvisionRepositoryAccessInput(
        email="emma.wilson@vdb.com",
        repository_name="velocity-admin-portal",
        access_level="write"
    )
    
    # First provision should succeed
    await tool.run(db, request)
    
    # Second provision should fail
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "already has access to this repository" in str(exc_info.value)


@pytest.mark.anyio
async def test_provision_github_access_invalid_level(db: InMemoryDatabase):
    """Test provisioning GitHub access with invalid access level."""
    from pydantic import ValidationError
    
    # Pydantic validates enum before tool.run() is called
    with pytest.raises(ValidationError):
        request = GitHubProvisionRepositoryAccessInput(
            email="emma.wilson@vdb.com",
            repository_name="velocity-core-api",
            access_level="invalid_level"
        )
