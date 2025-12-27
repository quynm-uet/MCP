"""AWS IAM tool: Check Access."""

from typing import List, Optional, Type

from mcp_core import Tool, InMemoryDatabase
from pydantic import BaseModel, Field, ConfigDict

from ..models import Employee, AWSAccess, AWSEnvironment, AWSAccessLevel


class AWSCheckAccessInput(BaseModel):
    """Input schema for checking AWS console access."""
    
    email: str = Field(..., description="Corporate email address", examples=["john.smith@vdb.com"])


class AWSAccessRecord(BaseModel):
    """AWS access record details."""
    
    environment: AWSEnvironment = Field(..., description="AWS environment")
    access_level: AWSAccessLevel = Field(..., description="Access level")
    is_temporary: bool = Field(..., description="Whether access is temporary")
    expires_at: Optional[str] = Field(None, description="Expiration timestamp in ISO 8601 format")


class AWSCheckAccessOutput(BaseModel):
    """Output schema for checking AWS console access."""
    
    model_config = ConfigDict(extra='forbid')
    
    access_records: List[AWSAccessRecord] = Field(..., description="Array of AWS access records")


class AWSAccessCheckAccessTool(Tool):
    """Check employee's current AWS access across all environments."""
    
    @property
    def name(self) -> str:
        return "aws_access_api_check_access"
    
    @property
    def description(self) -> str:
        return (
            "Returns all active AWS console access for an employee across development, "
            "staging, and production environments including access levels and expiration dates."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AWSCheckAccessInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AWSCheckAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: AWSCheckAccessInput) -> AWSCheckAccessOutput:
        """Check AWS console access for an employee."""
        # Find employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee with email '{request.email}' not found")
        
        employee = employees[0]
        
        # Get all active AWS access records for this employee
        all_accesses = db.get_all(AWSAccess)
        active_accesses = [
            a for a in all_accesses
            if a.employee_id == employee.id and a.is_active
        ]
        
        # Build access records list
        access_records = [
            AWSAccessRecord(
                environment=access.environment,
                access_level=access.access_level,
                is_temporary=access.is_temporary,
                expires_at=access.expires_at
            )
            for access in active_accesses
        ]
        
        return AWSCheckAccessOutput(access_records=access_records)
