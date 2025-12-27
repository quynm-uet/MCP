from typing import Type, Optional

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Asset, AssetStatus


class UpdateAssetStatusInput(BaseModel):
    """Input model for updating asset operational status."""

    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(
        ...,
        description=(
            "Unique asset identifier. "
            "Specifies which asset's status should be updated."
        ),
        examples=["AST-00012345"],
    )

    status: AssetStatus = Field(
        ...,
        description=(
            "New operational status for the asset. "
            "Used to reflect availability, outages, or maintenance state."
        ),
        examples=[AssetStatus.OUT_OF_SERVICE],
    )

    notes: Optional[str] = Field(
        None,
        description=(
            "Optional free-text notes explaining the status change. "
            "Typically used for maintenance context, failure details, or next steps."
        ),
        examples=["Compressor failure – awaiting replacement"],
    )


class UpdateAssetStatusOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(..., description="True if status was updated.")


class UpdateAssetStatusTool(Tool):

    @property
    def name(self) -> str:
        return "asset_api_update_asset_status"

    @property
    def description(self) -> str:
        return "Updates the operational status of an asset, such as marking it out of service or retired."

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateAssetStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateAssetStatusOutput

    async def run(
        self, db: InMemoryDatabase, request: UpdateAssetStatusInput
    ) -> UpdateAssetStatusOutput:

        asset = db.get_by_id(Asset, request.asset_id)
        if asset is None:
            raise Tool.ExecutionError(
                f"Asset not found: asset_id='{request.asset_id}'"
            )

        # Per specification: "Does NOT validate status transition logic - any status can be set."
        asset.status = request.status

        db.update(asset)

        return UpdateAssetStatusOutput(success=True)
