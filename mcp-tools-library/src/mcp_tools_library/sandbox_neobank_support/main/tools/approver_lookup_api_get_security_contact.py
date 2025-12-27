"""Tool implementation for getting security team contact."""

from typing import Any, Dict, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from mcp_core.utils.schema_utils import get_schema_without_refs
from pydantic import BaseModel, ConfigDict, Field

from mcp_tools_library.sandbox_neobank_support.main.models import (
    Employee,
    Department,
)


class GetSecurityContactInput(BaseModel):
    """Input for get_security_contact tool."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True, validate_assignment=True)
    
    # No input parameters needed


class GetSecurityContactOutput(BaseModel):
    """Output for get_security_contact tool."""

    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
        use_enum_values=True,
    )

    security_contact_email: str = Field(
        ..., description="Security team lead's email", examples=["amanda.lee@vdb.com"]
    )
    security_contact_name: str = Field(
        ..., description="Security team lead's name", examples=["Amanda Lee"]
    )


class GetSecurityContactTool(Tool):
    """Tool implementation for getting security team contact."""

    @property
    def name(self) -> str:
        return "approver_lookup_api_get_security_contact"

    @property
    def description(self) -> str:
        return (
            "Get the designated security team lead who handles security-related approvals for "
            "sensitive access requests. Returns the security contact's email and name. "
            "Queries the employees table to find the highest-level IT Security team member. "
            "Use when security team approval is required for sensitive system access such as "
            "customer PII, production infrastructure, or compliance-restricted systems."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetSecurityContactInput)

    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(GetSecurityContactOutput)

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetSecurityContactInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetSecurityContactOutput

    async def run(
        self, db: InMemoryDatabase, request: GetSecurityContactInput
    ) -> GetSecurityContactOutput:
        """Get security team contact."""
        try:
            # Get all employees
            all_employees = db.get_all(Employee)

            # Find IT Security team members and get the highest level
            security_lead = None
            max_level = -1
            
            for emp in all_employees:
                if emp.department == Department.IT_SECURITY:
                    if emp.level > max_level:
                        max_level = emp.level
                        security_lead = emp

            if not security_lead:
                raise Tool.ExecutionError("No IT Security team members found")

            # Return security contact information
            return GetSecurityContactOutput(
                security_contact_email=security_lead.email,
                security_contact_name=security_lead.full_name,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to get security contact: {str(e)}"
            raise Tool.ExecutionError(error_message)
