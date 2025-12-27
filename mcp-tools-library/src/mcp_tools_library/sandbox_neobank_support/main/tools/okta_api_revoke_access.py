"""Revoke Okta application access tool."""

from typing import Type
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee, OktaAppAccess

# Fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class OktaRevokeAccessInput(BaseModel):
    """Input model for okta_api_revoke_access tool."""
    
    email: str = Field(
        ...,
        description="Corporate email address",
        examples=["john.smith@vdb.com"]
    )
    app_name: str = Field(
        ...,
        description="Application name",
        examples=["Salesforce"]
    )


class OktaRevokeAccessOutput(BaseModel):
    """Output model for okta_api_revoke_access tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    revoked: bool = Field(..., description="Whether access was successfully revoked")
    revoked_at: str = Field(..., description="Timestamp of revocation in ISO 8601 format")


class OktaRevokeAccessTool(Tool):
    """Tool for removing application access for an employee."""
    
    @property
    def name(self) -> str:
        return "okta_api_revoke_access"
    
    @property
    def description(self) -> str:
        return (
            "Revokes an employee's access to a specific application through Okta SSO. "
            "Used for offboarding, role changes, or security-related access removal."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return OktaRevokeAccessInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return OktaRevokeAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: OktaRevokeAccessInput) -> OktaRevokeAccessOutput:
        """Revoke Okta application access."""
        # Get employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Find active access to revoke
        all_accesses = db.get_all(OktaAppAccess)
        active_accesses = [
            a for a in all_accesses 
            if a.employee_id == employee.id and a.app_name == request.app_name and a.is_active
        ]
        
        if not active_accesses:
            raise Tool.ExecutionError(f"No active access found to revoke for application: {request.app_name}")
        
        # Revoke the access
        access = active_accesses[0]
        revoked_at = FIXED_CURRENT_TIME.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        access.is_active = False
        access.revoked_at = revoked_at
        
        # Save updated record
        db.update(access)
        
        return OktaRevokeAccessOutput(
            revoked=True,
            revoked_at=revoked_at
        )
