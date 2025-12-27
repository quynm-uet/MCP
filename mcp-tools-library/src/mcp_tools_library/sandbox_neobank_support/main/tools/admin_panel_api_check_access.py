"""Tool implementation for checking Admin Panel access."""

from typing import Any, Dict, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.sandbox_neobank_support.main.models import (
    AdminPanelAccess,
    Employee,
)


class AdminPanelCheckAccessInput(BaseModel):
    """Input for admin_panel_api_check_access tool."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True, validate_assignment=True)

    email: str = Field(
        ...,
        description="Employee email address",
        examples=["john.smith@vdb.com"],
    )


class AdminPanelCheckAccessOutput(BaseModel):
    """Output for admin_panel_api_check_access tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
        use_enum_values=True,
    )

    has_access: bool = Field(
        ..., description="Whether employee has any admin panel access", examples=[True]
    )
    access_level: Optional[str] = Field(
        None, description="Current access level (read_only, read_write, admin)", examples=["read_only"]
    )


class AdminPanelCheckAccessTool(Tool):
    """Tool implementation for checking Admin Panel access."""

    @property
    def name(self) -> str:
        return "admin_panel_api_check_access"

    @property
    def description(self) -> str:
        return (
            "Check employee's admin panel access level. "
            "Verifies whether an employee has access to the internal admin panel for customer account management and returns their access level. "
            "Use to verify admin panel access before processing customer-related requests."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AdminPanelCheckAccessInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AdminPanelCheckAccessOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return AdminPanelCheckAccessInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return AdminPanelCheckAccessOutput

    async def run(
        self, db: InMemoryDatabase, request: AdminPanelCheckAccessInput
    ) -> AdminPanelCheckAccessOutput:
        """Check Admin Panel access for an employee."""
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

            # Get all Admin Panel access records
            all_access = db.get_all(AdminPanelAccess)

            # Find active access record for this employee
            access_record = None
            for access in all_access:
                if access.employee_id == employee.id and access.is_active:
                    access_record = access
                    break

            if not access_record:
                return AdminPanelCheckAccessOutput(
                    has_access=False,
                    access_level=None
                )

            # Return access information
            return AdminPanelCheckAccessOutput(
                has_access=True,
                access_level=access_record.access_level.value
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to check Admin Panel access: {str(e)}"
            raise Tool.ExecutionError(error_message)
