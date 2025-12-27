"""Tool implementation for getting employee's manager."""

from typing import Any, Dict, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.sandbox_neobank_support.main.models import Employee


class GetManagerInput(BaseModel):
    """Input for get_manager tool."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True, validate_assignment=True)

    email: str = Field(
        ...,
        description="Email of the employee to look up manager for",
        examples=["john.smith@vdb.com"],
    )


class GetManagerOutput(BaseModel):
    """Output for get_manager tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
        use_enum_values=True,
    )

    manager_email: str = Field(
        ..., description="Manager's corporate email", examples=["sarah.jones@vdb.com"]
    )
    manager_name: str = Field(
        ..., description="Manager's full name", examples=["Sarah Jones"]
    )
    manager_id: str = Field(
        ..., description="Manager's Workday ID", examples=["WD-000002"]
    )


class GetManagerTool(Tool):
    """Tool implementation for getting employee's manager."""

    @property
    def name(self) -> str:
        return "approver_lookup_api_get_manager"

    @property
    def description(self) -> str:
        return (
            "Get the direct manager for an employee by looking up the reporting relationship in the "
            "employees table. Returns the manager's email, name, and ID. "
            "Use this to determine the first-level approver in approval workflows. "
            "Queries the Workday HRIS data to find the manager relationship."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetManagerInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetManagerOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetManagerInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetManagerOutput

    async def run(self, db: InMemoryDatabase, request: GetManagerInput) -> GetManagerOutput:
        """Get manager details for an employee."""
        try:
            # Get all employees
            all_employees = db.get_all(Employee)

            # Find the employee by email
            employee = None
            for emp in all_employees:
                if emp.email == request.email:
                    employee = emp
                    break

            if not employee:
                raise Tool.ExecutionError(f"Employee not found: {request.email}")

            # Check if employee has a manager
            if not employee.manager_id:
                raise Tool.ExecutionError(
                    f"Employee has no manager: {request.email}"
                )

            # Find the manager by ID
            manager = None
            for emp in all_employees:
                if emp.id == employee.manager_id:
                    manager = emp
                    break

            if not manager:
                raise Tool.ExecutionError(
                    f"Manager not found for employee: {request.email}"
                )

            # Return manager information
            return GetManagerOutput(
                manager_email=manager.email,
                manager_name=manager.full_name,
                manager_id=manager.id,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to get manager: {str(e)}"
            raise Tool.ExecutionError(error_message)
