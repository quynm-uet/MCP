"""AWS IAM tool: Provision Console Access."""

from datetime import datetime, timezone
from typing import Type, Optional

from mcp_core import Tool, InMemoryDatabase
from pydantic import BaseModel, Field, ConfigDict

from ..models import Employee, AWSAccess, AWSEnvironment, AWSAccessLevel

# Use fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class AWSProvisionInput(BaseModel):
    """Input schema for provisioning AWS console access."""
    
    email: str = Field(..., description="Corporate email address", examples=["john.smith@vdb.com"])
    environment: AWSEnvironment = Field(..., description="AWS environment (development, staging, production)", examples=["development"])
    access_level: AWSAccessLevel = Field(..., description="Access level (read_only, power_user, admin)", examples=["read_only"])
    is_temporary: Optional[bool] = Field(False, description="Whether access is temporary", examples=[False])
    expires_at: Optional[str] = Field(None, description="Expiration timestamp in ISO 8601 format", examples=["2025-12-17T18:00:00Z"])


class AWSProvisionOutput(BaseModel):
    """Output schema for provisioning AWS console access."""
    
    model_config = ConfigDict(extra='forbid')
    
    aws_access_id: str = Field(..., description="Unique identifier for the access record (format: AWS-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class AWSAccessProvisionConsoleTool(Tool):
    """Grant AWS console access for a specific environment."""
    
    @property
    def name(self) -> str:
        return "aws_access_api_provision_console_access"
    
    @property
    def description(self) -> str:
        return (
            "Provisions AWS console access for an employee to a specific environment "
            "(development, staging, or production) with the specified access level. "
            "Production access is typically temporary and requires additional approval."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AWSProvisionInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AWSProvisionOutput
    
    async def run(self, db: InMemoryDatabase, request: AWSProvisionInput) -> AWSProvisionOutput:
        """Provision AWS console access for an employee."""
        # Find employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee with email '{request.email}' not found")
        
        employee = employees[0]
        
        # Check for existing active access to this environment
        all_accesses = db.get_all(AWSAccess)
        existing = [
            a for a in all_accesses 
            if a.employee_id == employee.id 
            and a.environment == request.environment 
            and a.is_active
        ]
        
        if existing:
            raise Tool.ExecutionError(
                f"Employee already has active access to {request.environment.value} environment"
            )
        
        # Generate new access ID
        access_count = len(all_accesses)
        access_id = f"AWS-{access_count + 1:08d}"
        
        # Create timestamp
        granted_at = FIXED_CURRENT_TIME.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        # Create new AWS access record
        new_access = AWSAccess(
            id=access_id,
            employee_id=employee.id,
            environment=request.environment,
            access_level=request.access_level,
            granted_at=granted_at,
            granted_by="system",
            is_temporary=request.is_temporary or False,
            expires_at=request.expires_at,
            is_active=True,
            revoked_at=None
        )
        
        # Save to database
        db.create(new_access)
        
        return AWSProvisionOutput(
            aws_access_id=access_id,
            granted_at=granted_at
        )
