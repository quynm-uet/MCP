"""Add vehicle tool for Policy Administration System."""

from typing import Optional, Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Policy, Vehicle, VehicleStatus


class AddVehicleInput(BaseModel):
    """Input model for add_vehicle tool."""
    
    policy_id: str = Field(..., description="The policy identifier", examples=["POL-0012345678"])
    vin: str = Field(..., description="Vehicle Identification Number (17 characters)", examples=["1HGCM82633A123456"])
    year: int = Field(..., description="Model year", examples=[2022])
    make: str = Field(..., description="Vehicle manufacturer", examples=["Honda"])
    model: str = Field(..., description="Vehicle model", examples=["Accord"])
    effective_date: str = Field(..., description="Date coverage becomes effective (YYYY-MM-DD)", examples=["2025-01-15"])
    uw_pending: Optional[bool] = Field(None, description="Whether underwriting review is required", examples=[False])


class AddVehicleOutput(BaseModel):
    """Output model for add_vehicle tool."""
    
    model_config = ConfigDict(extra='forbid')
    
    vehicle_id: str = Field(..., description="The newly created vehicle identifier")


class AddVehicleTool(Tool):
    """Tool for adding a new vehicle to an existing policy."""
    
    @property
    def name(self) -> str:
        return "add_vehicle"
    
    @property
    def description(self) -> str:
        return (
            "Creates a new vehicle record on the policy with the specified details. "
            "Sets initial coverage defaults."
        )
    
    @property
    def request_model(self) -> Type[BaseModel]:
        return AddVehicleInput
    
    @property
    def output_model(self) -> Type[BaseModel]:
        return AddVehicleOutput
    
    async def run(self, db: InMemoryDatabase, request: AddVehicleInput) -> AddVehicleOutput:
        """Add a new vehicle to a policy."""
        # Check if policy exists
        policy = db.get_by_id(Policy, request.policy_id)
        if policy is None:
            raise Tool.ExecutionError(f"Policy with ID '{request.policy_id}' not found")
        
        # Check if VIN already exists on this policy
        all_vehicles = db.get_all(Vehicle)
        for v in all_vehicles:
            if v.policy_id == request.policy_id and v.vin == request.vin:
                raise Tool.ExecutionError(f"VIN '{request.vin}' already exists on this policy")
        
        # Generate new vehicle ID deterministically
        PREFIX_FOR_NEW_IDS = "VEH-2"
        existing_ids = {v.id for v in all_vehicles if v.id.startswith(PREFIX_FOR_NEW_IDS)}
        count = 0
        while True:
            new_id = f"{PREFIX_FOR_NEW_IDS}-{count:06d}"
            if new_id not in existing_ids:
                break
            count += 1
        
        # Create new vehicle with default coverages
        new_vehicle = Vehicle(
            id=new_id,
            policy_id=request.policy_id,
            vin=request.vin,
            year=request.year,
            make=request.make,
            model=request.model,
            status=VehicleStatus.ACTIVE,
            effective_date=request.effective_date,
            date_added_to_policy=request.effective_date,
            collision_coverage=True,
            comprehensive_coverage=True,
            rental_coverage=False,
            uw_pending=request.uw_pending if request.uw_pending is not None else False
        )
        
        # Save to database
        db.create(new_vehicle)
        
        return AddVehicleOutput(vehicle_id=new_id)
