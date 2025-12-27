"""Tests for GitHub Enterprise - Check Repository Access Tool."""

import pytest

from mcp_core import InMemoryDatabase
from mcp_tools_library.sandbox_neobank_support.main.tools.github_api_check_repository_access import (
    GitHubCheckRepositoryAccessTool,
    GitHubCheckRepositoryAccessInput,
)


@pytest.mark.anyio
async def test_check_github_access_with_write_access(db: InMemoryDatabase):
    """Test checking GitHub access for employee with write access."""
    tool = GitHubCheckRepositoryAccessTool()
    request = GitHubCheckRepositoryAccessInput(
        email="john.smith@vdb.com",
        repository_name="velocity-core-api"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.access_level == "write"


@pytest.mark.anyio
async def test_check_github_access_with_read_access(db: InMemoryDatabase):
    """Test checking GitHub access for employee with read access."""
    tool = GitHubCheckRepositoryAccessTool()
    request = GitHubCheckRepositoryAccessInput(
        email="david.kim@vdb.com",
        repository_name="velocity-web-app"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.access_level == "read"


@pytest.mark.anyio
async def test_check_github_access_with_admin_access(db: InMemoryDatabase):
    """Test checking GitHub access for employee with admin access."""
    tool = GitHubCheckRepositoryAccessTool()
    request = GitHubCheckRepositoryAccessInput(
        email="sarah.jones@vdb.com",
        repository_name="velocity-core-api"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is True
    assert result.access_level == "admin"


@pytest.mark.anyio
async def test_check_github_access_without_access(db: InMemoryDatabase):
    """Test checking GitHub access for employee without access."""
    tool = GitHubCheckRepositoryAccessTool()
    request = GitHubCheckRepositoryAccessInput(
        email="alex.taylor@vdb.com",
        repository_name="velocity-core-api"
    )
    
    result = await tool.run(db, request)
    
    assert result.has_access is False
    assert result.access_level is None


@pytest.mark.anyio
async def test_check_github_access_employee_not_found(db: InMemoryDatabase):
    """Test checking GitHub access for non-existent employee."""
    tool = GitHubCheckRepositoryAccessTool()
    request = GitHubCheckRepositoryAccessInput(
        email="nonexistent@vdb.com",
        repository_name="velocity-core-api"
    )
    
    with pytest.raises(Exception) as exc_info:
        await tool.run(db, request)
    
    assert "Employee not found" in str(exc_info.value)
