"""BI Platform - Get Dashboard Details Tool."""

from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any, List

from mcp_core import InMemoryDatabase, Tool
from mcp_core.utils.schema_utils import get_schema_without_refs
from mcp_tools_library.sandbox_neobank_support.main.models import BIDashboard


class BIGetDashboardDetailsInput(BaseModel):
    """Input model for getting BI dashboard details."""
    
    model_config = ConfigDict(extra='forbid')
    
    dashboard_id: str = Field(..., description="Dashboard identifier", examples=["DASH-MARKETING-001"])


class BIGetDashboardDetailsOutput(BaseModel):
    """Output model for BI dashboard details."""
    
    model_config = ConfigDict(extra='forbid')
    
    dashboard_id: str = Field(..., description="Dashboard identifier")
    name: str = Field(..., description="Dashboard name")
    platform: str = Field(..., description="BI platform")
    data_sources: List[str] = Field(..., description="List of connected data sources")
    data_sensitivity: str = Field(..., description="Data sensitivity level")


class BIGetDashboardDetailsTool(Tool):
    """Tool for retrieving BI dashboard metadata."""
    
    @property
    def name(self) -> str:
        return "bi_platform_api_get_dashboard_details"
    
    @property
    def description(self) -> str:
        return "Retrieve metadata for a BI dashboard. Returns dashboard name, platform, connected data sources, and data sensitivity classification."
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(BIGetDashboardDetailsInput)
    
    @property
    def output_schema(self) -> Dict[str, Any]:
        return get_schema_without_refs(BIGetDashboardDetailsOutput)
    
    @property
    def request_model(self) -> type[BaseModel]:
        return BIGetDashboardDetailsInput
    
    @property
    def output_model(self) -> type[BaseModel]:
        return BIGetDashboardDetailsOutput
    
    async def run(self, db: InMemoryDatabase, request: BIGetDashboardDetailsInput) -> BIGetDashboardDetailsOutput:
        """Get dashboard details."""
        # Find dashboard by ID
        all_dashboards = db.get_all(BIDashboard)
        dashboards = [d for d in all_dashboards if d.id == request.dashboard_id]
        
        if not dashboards:
            raise Tool.ExecutionError(f"Dashboard not found: {request.dashboard_id}")
        
        dashboard = dashboards[0]
        
        # Parse data_sources from comma-separated string to list
        data_sources_list = [s.strip() for s in dashboard.data_sources.split(',')]
        
        return BIGetDashboardDetailsOutput(
            dashboard_id=dashboard.id,
            name=dashboard.dashboard_name,
            platform=dashboard.platform.value,
            data_sources=data_sources_list,
            data_sensitivity=dashboard.data_sensitivity.value
        )
