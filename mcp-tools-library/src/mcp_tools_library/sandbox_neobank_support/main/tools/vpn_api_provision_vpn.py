"""Provision VPN access tool."""

from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee, VPNAccess, VPNProfile

# Fixed current time for deterministic behavior
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class VPNProvisionInput(BaseModel):
    """Input model for vpn_api_provision_vpn tool."""
    
    email: str = Field(
        ...,
        description="Corporate email address",
        examples=["john.smith@vdb.com"]
    )
    vpn_profile: VPNProfile = Field(
        ...,
        description="VPN profile to grant",
        examples=["standard_employee"]
    )
    is_temporary: bool = Field(
        default=False,
        description="Whether access is temporary",
        examples=[False]
    )
    expires_at: Optional[str] = Field(
        None,
        description="Expiration timestamp in ISO 8601 format (required if is_temporary=True)",
        examples=["2025-12-24T18:00:00Z"]
    )


class VPNProvisionOutput(BaseModel):
    """Output model for vpn_api_provision_vpn tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    vpn_access_id: str = Field(..., description="Unique VPN access ID")
    granted_at: str = Field(..., description="Timestamp when granted in ISO 8601 format")


class VPNProvisionTool(Tool):
    """Tool for provisioning VPN profile access for an employee."""
    
    @property
    def name(self) -> str:
        return "vpn_api_provision_vpn"
    
    @property
    def description(self) -> str:
        return (
            "Grants an employee access to a specific VPN profile. "
            "Available profiles: standard_employee (basic remote access), engineer_dev (development environment), "
            "engineer_prod (production environment, requires approval), compliance (compliance systems), "
            "finance (financial systems). Can grant temporary or permanent access."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return VPNProvisionInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return VPNProvisionOutput
    
    async def run(self, db: InMemoryDatabase, request: VPNProvisionInput) -> VPNProvisionOutput:
        """Provision VPN access."""
        # Get employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee with email '{request.email}' not found")
        
        employee = employees[0]
        
        # Check if employee already has active access to this profile
        all_accesses = db.get_all(VPNAccess)
        existing_accesses = [
            a for a in all_accesses 
            if a.employee_id == employee.id and a.vpn_profile == request.vpn_profile and a.is_active
        ]
        
        if existing_accesses:
            raise Tool.ExecutionError(
                f"Employee already has active access to VPN profile '{request.vpn_profile.value}'"
            )
        
        # Validate temporary access
        if request.is_temporary and not request.expires_at:
            raise Tool.ExecutionError("expires_at is required when is_temporary is True")
        
        # Generate new VPN access ID
        existing_ids = [int(a.id.replace("VPN-", "")) for a in all_accesses]
        new_id_num = max(existing_ids) + 1 if existing_ids else 1
        new_id = f"VPN-{new_id_num:08d}"
        
        # Create new VPN access record
        granted_at = FIXED_CURRENT_TIME.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        new_access = VPNAccess(
            id=new_id,
            employee_id=employee.id,
            vpn_profile=request.vpn_profile,
            granted_at=granted_at,
            granted_by="system",
            is_temporary=request.is_temporary,
            expires_at=request.expires_at,
            is_active=True,
            revoked_at=None
        )
        
        db.create(new_access)
        
        return VPNProvisionOutput(
            vpn_access_id=new_id,
            granted_at=granted_at
        )
