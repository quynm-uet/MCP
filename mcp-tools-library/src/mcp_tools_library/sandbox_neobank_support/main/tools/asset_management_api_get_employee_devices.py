"""Tool for retrieving all hardware devices assigned to an employee."""

from datetime import datetime, timezone
from mcp_core.tool import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, Field, ConfigDict
from typing import List
from ..models import AssetAssignment, HardwareAsset, Employee


class GetEmployeeDevicesInput(BaseModel):
    """Input for asset_management_api_get_employee_devices."""
    
    model_config = ConfigDict(extra='forbid')
    
    email: str = Field(
        ...,
        description="Employee email address",
        examples=["john.smith@vdb.com"]
    )


class DeviceInfo(BaseModel):
    """Device information."""
    
    asset_id: str = Field(..., description="Asset ID")
    device_type: str = Field(..., description="Device type")
    device_model: str = Field(..., description="Device model")
    assigned_at: str = Field(..., description="Assignment timestamp")
    condition: str = Field(..., description="Device condition")
    age_months: int = Field(..., description="Device age in months")


class GetEmployeeDevicesOutput(BaseModel):
    """Output for asset_management_api_get_employee_devices."""
    
    employee_id: str = Field(..., description="Employee ID")
    devices: List[DeviceInfo] = Field(..., description="List of assigned devices")


class GetEmployeeDevicesTool(Tool):
    """Tool for getting all hardware devices assigned to an employee."""
    
    @property
    def name(self) -> str:
        return "asset_management_api_get_employee_devices"
    
    @property
    def description(self) -> str:
        return "Retrieve all hardware devices currently assigned to an employee. Returns device details including type, model, age, and condition."
    
    @property
    def request_model(self):
        return GetEmployeeDevicesInput
    
    @property
    def output_model(self):
        return GetEmployeeDevicesOutput
    
    async def run(self, db: InMemoryDatabase, request: GetEmployeeDevicesInput) -> GetEmployeeDevicesOutput:
        """Get all devices assigned to an employee."""
        # Get employee by email
        all_employees = db.get_all(Employee)
        employees = [e for e in all_employees if e.email == request.email]
        
        if not employees:
            raise Tool.ExecutionError(f"Employee not found: {request.email}")
        
        employee = employees[0]
        
        # Get all active assignments for this employee
        all_assignments = db.get_all(AssetAssignment)
        active_assignments = [
            a for a in all_assignments 
            if a.employee_id == employee.id and a.is_active
        ]
        
        # Get device details for each assignment
        all_assets = db.get_all(HardwareAsset)
        devices = []
        
        FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)
        
        for assignment in active_assignments:
            # Find the asset
            matching_assets = [a for a in all_assets if a.id == assignment.asset_id]
            if not matching_assets:
                continue
            
            asset = matching_assets[0]
            
            # Calculate age in months
            purchase_date = datetime.fromisoformat(asset.purchase_date.replace('Z', '+00:00'))
            age_months = int((FIXED_CURRENT_TIME - purchase_date).days / 30)
            
            devices.append(DeviceInfo(
                asset_id=asset.id,
                device_type=asset.device_type.value,
                device_model=asset.device_model,
                assigned_at=assignment.assigned_at,
                condition=asset.condition.value,
                age_months=age_months
            ))
        
        return GetEmployeeDevicesOutput(
            employee_id=employee.id,
            devices=devices
        )
