from typing import Type, Optional
from datetime import datetime, timezone

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Asset, WarrantyStatus

FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class CheckWarrantyStatusInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(
        ...,
        description=(
            "Unique asset identifier. "
            "Used to retrieve full details for a specific piece of equipment."
        ),
        examples=["AST-00012345"],
    )


class CheckWarrantyStatusOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    in_warranty: bool = Field(..., description="True if asset is under any warranty coverage.")
    warranty_status: WarrantyStatus = Field(..., description="Warranty status enum value.")
    warranty_expiration: Optional[datetime] = Field(None, description="Warranty expiration date if applicable.")
    extended_warranty: bool = Field(..., description="True if extended warranty is active.")


class CheckWarrantyStatusTool(Tool):
    @property
    def name(self) -> str:
        return "asset_api_check_warranty_status"

    @property
    def description(self) -> str:
        return (
            "Determines if an asset is under warranty, including extended warranty coverage. "
            "Returns warranty details for cost authorization decisions."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CheckWarrantyStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CheckWarrantyStatusOutput

    async def run(self, db: InMemoryDatabase, request: CheckWarrantyStatusInput) -> CheckWarrantyStatusOutput:
        asset = db.get_by_id(Asset, request.asset_id)
        if asset is None:
            raise Tool.ExecutionError(f"Asset not found: asset_id='{request.asset_id}'")

        now = FIXED_CURRENT_TIME

        # Ensure warranty_expiration has timezone info for comparison
        warranty_expiration = asset.warranty_expiration
        if warranty_expiration is not None and warranty_expiration.tzinfo is None:
            warranty_expiration = warranty_expiration.replace(tzinfo=timezone.utc)

        warranty_active = bool(warranty_expiration and warranty_expiration > now)
        in_warranty = warranty_active or asset.extended_warranty

        if asset.extended_warranty:
            warranty_status_value = WarrantyStatus.EXTENDED_WARRANTY
        elif warranty_active:
            warranty_status_value = WarrantyStatus.IN_WARRANTY
        elif warranty_expiration:
            warranty_status_value = WarrantyStatus.OUT_OF_WARRANTY
        else:
            warranty_status_value = WarrantyStatus.NOT_APPLICABLE

        return CheckWarrantyStatusOutput(
            in_warranty=in_warranty,
            warranty_status=warranty_status_value,
            warranty_expiration=warranty_expiration,
            extended_warranty=asset.extended_warranty,
        )
