"""Grant Okta application access tool."""

from typing import Type
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee, OktaAppAccess, GenericAccessLevel

# Fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class OktaProvisionAccessInput(BaseModel):
    """Input model for okta_api.provision_access tool."""
    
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
    access_level: GenericAccessLevel = Field(
        ...,
        description="Access level enum value",
        examples=["read_only"]
    )


class OktaProvisionAccessOutput(BaseModel):
    """Output model for okta_api.provision_access tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    app_access_id: str = Field(..., description="Unique identifier for the access record (format: OAA-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class OktaProvisionAccessTool(Tool):
    """Tool for granting application access to an employee via Okta SSO."""
    
    @property
    def name(self) -> str:
        return "okta_api_provision_access"
    
    @property
    def description(self) -> str:
        return (
            "Provisions access to a specified application for an employee through Okta. "
            "Creates the appropriate SSO assignment with the specified access level. "
            "This is the primary mechanism for granting access to most business applications."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return OktaProvisionAccessInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return OktaProvisionAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: OktaProvisionAccessInput) -> OktaProvisionAccessOutput:
        """Grant Okta application access."""
        # Get employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found in Okta directory: {request.email}")
        
        employee = employees[0]
        
        # Check if employee already has active access to this application
        all_accesses = db.get_all(OktaAppAccess)
        existing_accesses = [
            a for a in all_accesses 
            if a.employee_id == employee.id and a.app_name == request.app_name and a.is_active
        ]
        
        if existing_accesses:
            raise Tool.ExecutionError(f"Employee already has access to this application: {request.app_name}")
        
        # Generate new access ID
        access_count = len(all_accesses)
        new_access_id = f"OAA-{access_count + 1:08d}"
        
        # Create timestamp
        granted_at = FIXED_CURRENT_TIME.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        # Create new access record
        new_access = OktaAppAccess(
            id=new_access_id,
            employee_id=employee.id,
            app_name=request.app_name,
            access_level=request.access_level,
            granted_at=granted_at,
            granted_by="system",
            is_active=True
        )
        
        # Save to database
        db.create(new_access)
        
        return OktaProvisionAccessOutput(
            app_access_id=new_access_id,
            granted_at=granted_at
        )
