from typing import Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Asset


class GetAssetDetailsInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(
        ...,
        description=(
            "Unique asset identifier. "
            "Used to retrieve full details for a specific piece of equipment."
        ),
        examples=["AST-00012345"],
    )


class GetAssetDetailsOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    asset_data: dict = Field(
        ...,
        description="Full asset record from assets table including all fields: id, name, serial_number, asset_tag, status, account_id, store_number, equipment_type, equipment_category, manufacturer, model_number, install_date, purchase_date, warranty_expiration, extended_warranty, last_service_date, service_vendor_id, criticality, age_months, total_service_calls.",
    )


class GetAssetDetailsTool(Tool):

    @property
    def name(self) -> str:
        return "asset_api_get_asset_details"

    @property
    def description(self) -> str:
        return "Retrieves complete asset record including warranty details, vendor, installation date, and service call count."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetAssetDetailsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetAssetDetailsOutput

    async def run(
        self, db: InMemoryDatabase, request: GetAssetDetailsInput
    ) -> GetAssetDetailsOutput:

        asset = db.get_by_id(Asset, request.asset_id)

        if asset is None:
            all_assets = db.get_all(Asset)
            for a in all_assets:
                if a.asset_tag == request.asset_id:
                    asset = a
                    break

        if asset is None:
            raise Tool.ExecutionError(f"Asset not found: asset_id='{request.asset_id}'")

        return GetAssetDetailsOutput(asset_data=asset.model_dump(mode="json"))
