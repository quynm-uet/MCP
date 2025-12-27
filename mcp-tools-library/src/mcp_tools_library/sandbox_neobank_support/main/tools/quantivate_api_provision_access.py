"""Quantivate Compliance Case Management - Provision Access Tool."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    QuantivateAccess,
    Employee,
    QuantivateRole,
)

FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


class QuantivateProvisionAccessInput(BaseModel):
    """Input model for Quantivate provision access."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    role: QuantivateRole = Field(..., description="Role: case_manager, analyst, compliance_officer, admin", examples=["case_manager"])


class QuantivateProvisionAccessOutput(BaseModel):
    """Output model for Quantivate provision access."""
    
    model_config = ConfigDict(extra='forbid')
    
    quantivate_access_id: str = Field(..., description="Unique identifier for the access record (format: QNT-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class QuantivateProvisionAccessTool(Tool):
    """Tool for provisioning Quantivate compliance case management access."""
    
    @property
    def name(self) -> str:
        return "quantivate_api_provision_access"
    
    @property
    def description(self) -> str:
        return "Grant Quantivate compliance case management access. Provisions access to the Quantivate compliance case management system at the specified role level."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(QuantivateProvisionAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(QuantivateProvisionAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return QuantivateProvisionAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return QuantivateProvisionAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: QuantivateProvisionAccessInput) -> QuantivateProvisionAccessOutput:
        """Provision Quantivate access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Check if employee already has active access
        all_access = db.get_all(QuantivateAccess)
        existing_access = [a for a in all_access if a.employee_id == employee.id and a.is_active]
        
        if existing_access:
            raise Tool.ExecutionError(f"Employee already has Quantivate access")
        
        # Generate new access ID
        all_existing = db.get_all(QuantivateAccess)
        next_id = len(all_existing) + 1
        access_id = f"QNT-{next_id:08d}"
        
        # Create new access record
        new_access = QuantivateAccess(
            id=access_id,
            employee_id=employee.id,
            role=request.role,
            granted_at=FIXED_CURRENT_TIME,
            granted_by="system",
            is_active=True
        )
        
        db.create(new_access)
        
        return QuantivateProvisionAccessOutput(
            quantivate_access_id=access_id,
            granted_at=FIXED_CURRENT_TIME.isoformat()
        )