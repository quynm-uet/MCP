"""Tool implementation for checking GitHub repository access."""

from typing import Any, Dict, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.sandbox_neobank_support.main.models import (
    GitHubAccess,
    Employee,
)


class GitHubCheckRepositoryAccessInput(BaseModel):
    """Input for github_api_check_repository_access tool."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True, validate_assignment=True)

    email: str = Field(
        ...,
        description="Employee email address",
        examples=["john.smith@vdb.com"],
    )
    repository_name: str = Field(
        ...,
        description="Repository name",
        examples=["velocity-core-api"],
    )


class GitHubCheckRepositoryAccessOutput(BaseModel):
    """Output for github_api_check_repository_access tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
        use_enum_values=True,
    )

    has_access: bool = Field(
        ..., description="Whether employee has access to the repository", examples=[True]
    )
    access_level: Optional[str] = Field(
        None, description="Current access level (read, write, admin)", examples=["write"]
    )


class GitHubCheckRepositoryAccessTool(Tool):
    """Tool implementation for checking GitHub repository access."""

    @property
    def name(self) -> str:
        return "github_api_check_repository_access"

    @property
    def description(self) -> str:
        return (
            "Check employee's access to a specific GitHub repository. "
            "Verifies whether an employee has access to a specific GitHub repository and returns their access level. "
            "Use to verify developer access to code repositories."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GitHubCheckRepositoryAccessInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GitHubCheckRepositoryAccessOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return GitHubCheckRepositoryAccessInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GitHubCheckRepositoryAccessOutput

    async def run(
        self, db: InMemoryDatabase, request: GitHubCheckRepositoryAccessInput
    ) -> GitHubCheckRepositoryAccessOutput:
        """Check GitHub repository access for an employee."""
        try:
            # Get all employees
            all_employees = db.get_all(Employee)

            # Find employee by email
            employee = None
            for emp in all_employees:
                if emp.email == request.email:
                    employee = emp
                    break

            if not employee:
                raise Tool.ExecutionError(f"Employee not found: {request.email}")

            # Get all GitHub access records
            all_access = db.get_all(GitHubAccess)

            # Find active access record for this employee and repository
            access_record = None
            for access in all_access:
                if (access.employee_id == employee.id and 
                    access.repository_name == request.repository_name and 
                    access.is_active):
                    access_record = access
                    break

            if not access_record:
                return GitHubCheckRepositoryAccessOutput(
                    has_access=False,
                    access_level=None
                )

            # Return access information
            return GitHubCheckRepositoryAccessOutput(
                has_access=True,
                access_level=access_record.access_level.value
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to check GitHub repository access: {str(e)}"
            raise Tool.ExecutionError(error_message)
