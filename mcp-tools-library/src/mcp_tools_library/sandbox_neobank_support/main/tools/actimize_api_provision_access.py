"""Actimize AML Platform - Provision Access Tool."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    ActimizeAccess,
    ActimizeAccessLevel,
    Employee,
)

FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


class ActimizeProvisionAccessInput(BaseModel):
    """Input model for Actimize provision access."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    access_level: ActimizeAccessLevel = Field(..., description="Access level: analyst, investigator, admin", examples=["analyst"])


class ActimizeProvisionAccessOutput(BaseModel):
    """Output model for Actimize provision access."""
    
    model_config = ConfigDict(extra='forbid')
    
    actimize_access_id: str = Field(..., description="Unique identifier for the access record (format: ACT-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class ActimizeProvisionAccessTool(Tool):
    """Tool for provisioning Actimize AML transaction monitoring access."""
    
    @property
    def name(self) -> str:
        return "actimize_api_provision_access"
    
    @property
    def description(self) -> str:
        return "Grant Actimize transaction monitoring system access. Provisions access to the Actimize AML transaction monitoring platform for compliance team members at the specified access level."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ActimizeProvisionAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(ActimizeProvisionAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return ActimizeProvisionAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return ActimizeProvisionAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: ActimizeProvisionAccessInput) -> ActimizeProvisionAccessOutput:
        """Provision Actimize access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Check if employee already has active access
        all_access = db.get_all(ActimizeAccess)
        existing_access = [a for a in all_access if a.employee_id == employee.id and a.is_active]
        
        if existing_access:
            raise Tool.ExecutionError(f"Employee already has Actimize access")
        
        # Generate new access ID
        all_existing = db.get_all(ActimizeAccess)
        next_id = len(all_existing) + 1
        access_id = f"ACT-{next_id:08d}"
        
        # Create new access record
        new_access = ActimizeAccess(
            id=access_id,
            employee_id=employee.id,
            access_level=request.access_level,
            granted_at=FIXED_CURRENT_TIME,
            granted_by="system",
            is_active=True
        )
        
        db.create(new_access)
        
        return ActimizeProvisionAccessOutput(
            actimize_access_id=access_id,
            granted_at=FIXED_CURRENT_TIME.isoformat()
        )
