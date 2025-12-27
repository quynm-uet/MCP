"""BI Platform - Provision Dashboard Access Tool."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    BIDashboardAccess,
    BIDashboard,
    Employee,
    BIPlatform,
    BIPermissionLevel,
)

# Fixed timestamp for deterministic testing
FIXED_CURRENT_TIME = datetime(2025, 12, 18, 10, 0, 0, tzinfo=timezone.utc)


class BIProvisionDashboardAccessInput(BaseModel):
    """Input model for BI dashboard access provisioning."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    platform: BIPlatform = Field(..., description="BI platform: tableau, powerbi, looker", examples=["tableau"])
    dashboard_id: str = Field(..., description="Dashboard identifier", examples=["DASH-MARKETING-001"])
    permission_level: BIPermissionLevel = Field(..., description="Permission level: viewer, editor", examples=["viewer"])


class BIProvisionDashboardAccessOutput(BaseModel):
    """Output model for BI dashboard access provisioning."""
    
    model_config = ConfigDict(extra='forbid')
    
    bi_access_id: str = Field(..., description="Unique identifier for the access record (format: BIA-########)")
    granted_at: str = Field(..., description="Timestamp when access was granted in ISO 8601 format")


class BIProvisionDashboardAccessTool(Tool):
    """Tool for provisioning BI dashboard access."""
    
    @property
    def name(self) -> str:
        return "bi_platform_api_provision_dashboard_access"
    
    @property
    def description(self) -> str:
        return "Grant employee access to a BI platform dashboard. Supports multiple BI platforms (Tableau, Power BI, Looker) with viewer or editor permissions."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(BIProvisionDashboardAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(BIProvisionDashboardAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return BIProvisionDashboardAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return BIProvisionDashboardAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: BIProvisionDashboardAccessInput) -> BIProvisionDashboardAccessOutput:
        """Provision BI dashboard access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Validate dashboard exists
        all_dashboards = db.get_all(BIDashboard)
        dashboards = [d for d in all_dashboards if d.id == request.dashboard_id]
        
        if not dashboards:
            raise Tool.ExecutionError(f"Dashboard not found: {request.dashboard_id}")
        
        dashboard = dashboards[0]
        
        # Check if dashboard is on the requested platform
        if dashboard.platform.value != request.platform:
            raise Tool.ExecutionError(
                f"Dashboard {request.dashboard_id} is on platform {dashboard.platform.value}, not {request.platform}"
            )
        
        # Check for duplicate active access
        all_access = db.get_all(BIDashboardAccess)
        existing_access = [
            a for a in all_access 
            if a.employee_id == employee.id 
            and a.dashboard_id == request.dashboard_id
            and a.is_active
        ]
        
        if existing_access:
            raise Tool.ExecutionError(
                f"Employee already has active access to dashboard {request.dashboard_id}"
            )
        
        # Generate access ID with BIA- prefix (deterministic)
        next_id = len(all_access) + 1
        access_id = f"BIA-{next_id:08d}"
        
        # Create new access record
        new_access = BIDashboardAccess(
            id=access_id,
            employee_id=employee.id,
            platform=request.platform,
            dashboard_id=request.dashboard_id,
            permission_level=request.permission_level,
            is_active=True,
            granted_at=FIXED_CURRENT_TIME
        )
        
        db.create(new_access)
        
        return BIProvisionDashboardAccessOutput(
            bi_access_id=access_id,
            granted_at=FIXED_CURRENT_TIME.isoformat()
        )
