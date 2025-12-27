"""Get software license cost tool."""

from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import SoftwareLicense, LicenseType


class LicenseGetCostInput(BaseModel):
    """Input model for license_management_api_get_cost tool."""
    
    software_name: str = Field(
        ...,
        description="Software product name",
        examples=["Tableau"]
    )


class LicenseGetCostOutput(BaseModel):
    """Output model for license_management_api_get_cost tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    annual_cost_per_license: Optional[int] = Field(None, description="Annual cost per license in USD. Null for free/bundled software")
    license_type: LicenseType = Field(..., description="Type of license")


class LicenseGetCostTool(Tool):
    """Tool for getting the annual cost for a software license."""
    
    @property
    def name(self) -> str:
        return "license_management_api_get_cost"
    
    @property
    def description(self) -> str:
        return (
            "Returns the annual per-license cost for a software product. "
            "Used for budget approval workflows and cost tracking."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return LicenseGetCostInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return LicenseGetCostOutput
    
    async def run(self, db: InMemoryDatabase, request: LicenseGetCostInput) -> LicenseGetCostOutput:
        """Get cost information for a software license."""
        # Get all software licenses
        all_licenses = db.get_all(SoftwareLicense)
        
        # Find license by software name (case-insensitive match)
        matching_licenses = [
            lic for lic in all_licenses 
            if lic.software_name.lower() == request.software_name.lower()
        ]
        
        if not matching_licenses:
            raise Tool.ExecutionError(f"Software not found: {request.software_name}")
        
        license_pool = matching_licenses[0]
        
        return LicenseGetCostOutput(
            annual_cost_per_license=license_pool.annual_cost_per_license,
            license_type=license_pool.license_type
        )
