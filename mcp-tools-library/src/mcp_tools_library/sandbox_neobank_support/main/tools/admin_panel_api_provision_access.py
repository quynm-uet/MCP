"""Admin Panel - Provision Access Tool."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    AdminPanelAccess,
    Employee,
    GenericAccessLevel,
)

FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


class AdminPanelProvisionAccessInput(BaseModel):
    """Input model for Admin Panel provision access."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    access_level: GenericAccessLevel = Field(..., description="Access level: read_only, read_write, admin", examples=["read_only"])
    business_justification: str = Field(..., description="Business justification for audit", examples=["Customer support role requires account lookup capability"])


class AdminPanelProvisionAccessOutput(BaseModel):
    """Output model for Admin Panel provision access."""
    
    model_config = ConfigDict(extra='forbid')
    
    admin_panel_access_id: str = Field(..., description="Unique identifier for the access record (format: APA-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class AdminPanelProvisionAccessTool(Tool):
    """Tool for provisioning Admin Panel access."""
    
    @property
    def name(self) -> str:
        return "admin_panel_api_provision_access"
    
    @property
    def description(self) -> str:
        return "Grant admin panel access for customer account management. Provisions access to the internal admin panel used for customer account management. Requires business justification for audit purposes."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AdminPanelProvisionAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(AdminPanelProvisionAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return AdminPanelProvisionAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return AdminPanelProvisionAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: AdminPanelProvisionAccessInput) -> AdminPanelProvisionAccessOutput:
        """Provision Admin Panel access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Check if employee already has active access
        all_access = db.get_all(AdminPanelAccess)
        existing_access = [a for a in all_access if a.employee_id == employee.id and a.is_active]
        
        if existing_access:
            raise Tool.ExecutionError(f"Employee already has admin panel access")
        
        # Generate new access ID
        all_existing = db.get_all(AdminPanelAccess)
        next_id = len(all_existing) + 1
        access_id = f"APA-{next_id:08d}"
        
        # Create new access record
        new_access = AdminPanelAccess(
            id=access_id,
            employee_id=employee.id,
            access_level=request.access_level,
            business_justification=request.business_justification,
            granted_at=FIXED_CURRENT_TIME,
            granted_by="system",
            is_active=True
        )
        
        db.create(new_access)
        
        return AdminPanelProvisionAccessOutput(
            admin_panel_access_id=access_id,
            granted_at=FIXED_CURRENT_TIME.isoformat()
        )
