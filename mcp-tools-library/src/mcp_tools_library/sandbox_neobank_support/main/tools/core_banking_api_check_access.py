"""Tool implementation for checking Core Banking access."""

from typing import Any, Dict, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.sandbox_neobank_support.main.models import (
    CoreBankingAccess,
    Employee,
)


class CheckAccessInput(BaseModel):
    """Input for check_access tool."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True, validate_assignment=True)

    employee_email: str = Field(
        ...,
        description="Email of the employee to check access for",
        examples=["john.smith@vdb.com"],
    )


class CheckAccessOutput(BaseModel):
    """Output for check_access tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
        use_enum_values=True,
    )

    has_access: bool = Field(
        ..., description="Whether employee has active Core Banking access", examples=[True]
    )
    access_level: str = Field(
        ..., description="Access level if access exists", examples=["read_write"]
    )
    granted_at: str = Field(
        ..., description="When access was granted", examples=["2025-11-15T09:00:00Z"]
    )


class CheckAccessTool(Tool):
    """Tool implementation for checking Core Banking access."""

    @property
    def name(self) -> str:
        return "core_banking_api_check_access"

    @property
    def description(self) -> str:
        return (
            "Check if an employee has access to the Core Banking platform and retrieve their access level. "
            "Returns access status, permission level (read-only, read-write, admin), and grant date. "
            "Use this before attempting customer account operations to verify the employee has appropriate permissions. "
            "Common use case: validating access before processing customer service requests that require account lookups."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(CheckAccessInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(CheckAccessOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return CheckAccessInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CheckAccessOutput

    async def run(
        self, db: InMemoryDatabase, request: CheckAccessInput
    ) -> CheckAccessOutput:
        """Check Core Banking access for an employee."""
        try:
            # Get all employees
            all_employees = db.get_all(Employee)

            # Find employee by email
            employee = None
            for emp in all_employees:
                if emp.email == request.employee_email:
                    employee = emp
                    break

            if not employee:
                raise Tool.ExecutionError(f"Employee not found: {request.employee_email}")

            # Get all Core Banking access records
            all_access = db.get_all(CoreBankingAccess)

            # Find access record for this employee
            access_record = None
            for access in all_access:
                if access.employee_id == employee.id:
                    access_record = access
                    break

            if not access_record:
                raise Tool.ExecutionError(
                    f"No Core Banking access found for employee: {request.employee_email}"
                )

            # Return access information
            return CheckAccessOutput(
                has_access=True,
                access_level=access_record.access_level.value,
                granted_at=access_record.granted_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to check Core Banking access: {str(e)}"
            raise Tool.ExecutionError(error_message)
