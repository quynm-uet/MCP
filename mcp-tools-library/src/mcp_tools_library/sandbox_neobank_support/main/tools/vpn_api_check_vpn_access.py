"""Check VPN access tool."""

from typing import Type, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee, VPNAccess, VPNProfile


class VPNCheckAccessInput(BaseModel):
    """Input model for vpn_api_check_vpn_access tool."""
    
    email: str = Field(
        ...,
        description="Corporate email address",
        examples=["john.smith@vdb.com"]
    )


class VPNAccessRecord(BaseModel):
    """Individual VPN access record."""
    
    model_config = ConfigDict(extra='forbid')
    
    vpn_profile: VPNProfile = Field(..., description="VPN profile")
    granted_at: str = Field(..., description="When access was granted")
    is_temporary: bool = Field(..., description="Whether access is temporary")
    expires_at: str | None = Field(None, description="Expiration timestamp if temporary")


class VPNCheckAccessOutput(BaseModel):
    """Output model for vpn_api_check_vpn_access tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    access_records: List[VPNAccessRecord] = Field(..., description="List of active VPN access records")


class VPNCheckAccessTool(Tool):
    """Tool for checking employee's current VPN access."""
    
    @property
    def name(self) -> str:
        return "vpn_api_check_vpn_access"
    
    @property
    def description(self) -> str:
        return (
            "Checks which VPN profiles an employee currently has access to. "
            "Returns all active VPN access records for the employee."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return VPNCheckAccessInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return VPNCheckAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: VPNCheckAccessInput) -> VPNCheckAccessOutput:
        """Check VPN access."""
        # Get employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee with email '{request.email}' not found")
        
        employee = employees[0]
        
        # Get all active VPN accesses for this employee
        all_accesses = db.get_all(VPNAccess)
        active_accesses = [
            a for a in all_accesses 
            if a.employee_id == employee.id and a.is_active
        ]
        
        # Build access records
        access_records = [
            VPNAccessRecord(
                vpn_profile=access.vpn_profile,
                granted_at=access.granted_at,
                is_temporary=access.is_temporary,
                expires_at=access.expires_at
            )
            for access in active_accesses
        ]
        
        return VPNCheckAccessOutput(access_records=access_records)
