"""GitHub Enterprise - Provision Repository Access Tool."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    GitHubAccess,
    Employee,
    GitHubAccessLevel,
)

FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


class GitHubProvisionRepositoryAccessInput(BaseModel):
    """Input model for GitHub provision repository access."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    repository_name: str = Field(..., description="Repository name", examples=["velocity-core-api"])
    access_level: GitHubAccessLevel = Field(..., description="Access level: read, write, admin", examples=["write"])


class GitHubProvisionRepositoryAccessOutput(BaseModel):
    """Output model for GitHub provision repository access."""
    
    model_config = ConfigDict(extra='forbid')
    
    github_access_id: str = Field(..., description="Unique identifier for the access record (format: GHA-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class GitHubProvisionRepositoryAccessTool(Tool):
    """Tool for provisioning GitHub repository access."""
    
    @property
    def name(self) -> str:
        return "github_api_provision_repository_access"
    
    @property
    def description(self) -> str:
        return "Grant access to a GitHub repository. Provisions access to a specific GitHub repository at the specified access level. Typically used for engineering team members."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GitHubProvisionRepositoryAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GitHubProvisionRepositoryAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return GitHubProvisionRepositoryAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return GitHubProvisionRepositoryAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: GitHubProvisionRepositoryAccessInput) -> GitHubProvisionRepositoryAccessOutput:
        """Provision GitHub repository access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Check if employee already has active access to this repository
        all_access = db.get_all(GitHubAccess)
        existing_access = [a for a in all_access if a.employee_id == employee.id and a.repository_name == request.repository_name and a.is_active]
        
        if existing_access:
            raise Tool.ExecutionError(f"Employee already has access to this repository")
        
        # Generate new access ID
        all_existing = db.get_all(GitHubAccess)
        next_id = len(all_existing) + 1
        access_id = f"GHA-{next_id:08d}"
        
        # Create new access record
        new_access = GitHubAccess(
            id=access_id,
            employee_id=employee.id,
            repository_name=request.repository_name,
            access_level=request.access_level,
            granted_at=FIXED_CURRENT_TIME,
            granted_by="system",
            is_active=True
        )
        
        db.create(new_access)
        
        return GitHubProvisionRepositoryAccessOutput(
            github_access_id=access_id,
            granted_at=FIXED_CURRENT_TIME.isoformat()
        )
