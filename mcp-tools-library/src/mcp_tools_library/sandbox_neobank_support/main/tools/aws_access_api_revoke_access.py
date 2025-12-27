"""AWS IAM tool: Revoke Access."""

from datetime import datetime, timezone
from typing import Type

from mcp_core import Tool, InMemoryDatabase
from pydantic import BaseModel, Field, ConfigDict

from ..models import Employee, AWSAccess, AWSEnvironment

# Use fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class AWSRevokeAccessInput(BaseModel):
    """Input schema for revoking AWS console access."""
    
    email: str = Field(..., description="Corporate email address", examples=["john.smith@vdb.com"])
    environment: AWSEnvironment = Field(..., description="AWS environment (development, staging, production)", examples=["production"])


class AWSRevokeAccessOutput(BaseModel):
    """Output schema for revoking AWS console access."""
    
    model_config = ConfigDict(extra='forbid')
    
    revoked: bool = Field(..., description="Whether access was successfully revoked")
    revoked_at: str = Field(..., description="Timestamp of revocation in ISO 8601 format")


class AWSAccessRevokeAccessTool(Tool):
    """Remove AWS console access for a specific environment."""
    
    @property
    def name(self) -> str:
        return "aws_access_api_revoke_access"
    
    @property
    def description(self) -> str:
        return (
            "Revokes an employee's AWS console access for a specific environment. "
            "Used for offboarding, security incidents, or when temporary access expires."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AWSRevokeAccessInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AWSRevokeAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: AWSRevokeAccessInput) -> AWSRevokeAccessOutput:
        """Revoke AWS console access for an employee."""
        # Find employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee with email '{request.email}' not found")
        
        employee = employees[0]
        
        # Find active access for this environment
        all_accesses = db.get_all(AWSAccess)
        active_accesses = [
            a for a in all_accesses
            if a.employee_id == employee.id
            and a.environment == request.environment
            and a.is_active
        ]
        
        if not active_accesses:
            raise Tool.ExecutionError(
                f"No active access found to revoke for {request.environment.value} environment"
            )
        
        # Update access record to revoke it
        active_access = active_accesses[0]
        active_access.is_active = False
        active_access.revoked_at = FIXED_CURRENT_TIME.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        db.update(active_access)
        
        return AWSRevokeAccessOutput(
            revoked=True,
            revoked_at=active_access.revoked_at
        )
