"""BI Platform - Check Access Tool."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any, List

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import (
    BIDashboardAccess,
    BIDashboard,
    Employee,
)


class BICheckAccessInput(BaseModel):
    """Input model for BI platform access check."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(..., description="Employee email address", examples=["john.smith@vdb.com"])
    platform: str = Field(..., description="BI platform to check: tableau, powerbi, looker", examples=["tableau"])


class BIDashboardAccessRecord(BaseModel):
    """Single dashboard access record."""
    
    model_config = ConfigDict(extra='forbid')
    
    dashboard_id: str = Field(..., description="Dashboard identifier")
    dashboard_name: str = Field(..., description="Dashboard name")
    permission_level: str = Field(..., description="Permission level")
    granted_at: str = Field(..., description="When access was granted")


class BICheckAccessOutput(BaseModel):
    """Output model for BI platform access check."""
    
    model_config = ConfigDict(extra='forbid')
    
    accessible_dashboards: List[BIDashboardAccessRecord] = Field(..., description="List of accessible dashboards")


class BICheckAccessTool(Tool):
    """Tool for checking employee's BI platform dashboard access."""
    
    @property
    def name(self) -> str:
        return "bi_platform_api_check_access"
    
    @property
    def description(self) -> str:
        return "Check employee's access to BI platform dashboards. Returns all dashboards the employee can access on the specified platform with permission levels."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(BICheckAccessInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(BICheckAccessOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return BICheckAccessInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return BICheckAccessOutput
    
    async def run(self, db: InMemoryDatabase, request: BICheckAccessInput) -> BICheckAccessOutput:
        """Check BI platform access for an employee."""
        # Validate employee exists
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Validate platform
        valid_platforms = ["tableau", "powerbi", "looker"]
        if request.platform not in valid_platforms:
            raise Tool.ExecutionError(f"Invalid platform. Must be one of: {', '.join(valid_platforms)}")
        
        # Get all active access records for employee
        all_access = db.get_all(BIDashboardAccess)
        employee_access = [a for a in all_access if a.employee_id == employee.id and a.is_active]
        
        # Get all dashboards on the platform
        all_dashboards = db.get_all(BIDashboard)
        platform_dashboards = {d.id: d for d in all_dashboards if d.platform.value == request.platform}
        
        # Build list of accessible dashboards
        accessible_dashboards = []
        for access in employee_access:
            if access.dashboard_id in platform_dashboards:
                dashboard = platform_dashboards[access.dashboard_id]
                accessible_dashboards.append(
                    BIDashboardAccessRecord(
                        dashboard_id=access.dashboard_id,
                        dashboard_name=dashboard.dashboard_name,
                        permission_level=access.permission_level,
                        granted_at=access.granted_at.isoformat()
                    )
                )
        
        return BICheckAccessOutput(accessible_dashboards=accessible_dashboards)
