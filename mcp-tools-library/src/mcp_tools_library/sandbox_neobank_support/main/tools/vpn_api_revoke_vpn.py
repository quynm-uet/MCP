"""Revoke VPN access tool."""

from typing import Type
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee, VPNAccess, VPNProfile

# Fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class VPNRevokeInput(BaseModel):
    """Input model for vpn_api_revoke_vpn tool."""
    
    email: str = Field(
        ...,
        description="Corporate email address",
        examples=["john.smith@vdb.com"]
    )
    vpn_profile: VPNProfile = Field(
        ...,
        description="VPN profile to revoke",
        examples=["standard_employee"]
    )


class VPNRevokeOutput(BaseModel):
    """Output model for vpn_api_revoke_vpn tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    revoked: bool = Field(..., description="Whether access was successfully revoked")
    revoked_at: str = Field(..., description="Timestamp of revocation in ISO 8601 format")


class VPNRevokeTool(Tool):
    """Tool for removing VPN profile access from an employee."""
    
    @property
    def name(self) -> str:
        return "vpn_api_revoke_vpn"
    
    @property
    def description(self) -> str:
        return (
            "Revokes an employee's access to a specific VPN profile. "
            "Used for offboarding, role changes, or security-related access removal."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return VPNRevokeInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return VPNRevokeOutput
    
    async def run(self, db: InMemoryDatabase, request: VPNRevokeInput) -> VPNRevokeOutput:
        """Revoke VPN access."""
        # Get employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee with email '{request.email}' not found")
        
        employee = employees[0]
        
        # Find active access to revoke
        all_accesses = db.get_all(VPNAccess)
        active_accesses = [
            a for a in all_accesses 
            if a.employee_id == employee.id and a.vpn_profile == request.vpn_profile and a.is_active
        ]
        
        if not active_accesses:
            raise Tool.ExecutionError(
                f"No active access found to revoke for VPN profile '{request.vpn_profile.value}'"
            )
        
        # Revoke the access
        access = active_accesses[0]
        revoked_at = FIXED_CURRENT_TIME.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        access.is_active = False
        access.revoked_at = revoked_at
        
        # Save updated record
        db.update(access)
        
        return VPNRevokeOutput(
            revoked=True,
            revoked_at=revoked_at
        )
