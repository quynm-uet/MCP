from typing import Type, List, Optional

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Asset, EquipmentType


class GetStoreAssetsInput(BaseModel):
    """Input model for retrieving store assets/equipment."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description=(
            "Unique store identifier for which assets should be retrieved."
        ),
        examples=["STR-00001234"],
    )

    equipment_type: Optional[EquipmentType] = Field(
        None,
        description=(
            "Optional equipment type filter. "
            "If provided, only assets of the specified equipment type are returned."
        ),
        examples=["espresso_machine"],
    )


class GetStoreAssetsOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    assets: List[dict] = Field(
        ...,
        description="Array of asset records with id, name, serial_number, asset_tag, status, equipment_type, equipment_category, manufacturer, model_number, warranty_expiration, age_months, total_service_calls.",
    )


class GetStoreAssetsTool(Tool):

    @property
    def name(self) -> str:
        return "asset_api_get_store_assets"

    @property
    def description(self) -> str:
        return "Retrieves all assets/equipment at a store, optionally filtered by equipment type. " \
        "Returns warranty status, age, and service history summary."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetStoreAssetsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetStoreAssetsOutput

    async def run(
        self, db: InMemoryDatabase, request: GetStoreAssetsInput
    ) -> GetStoreAssetsOutput:

        all_assets = db.get_all(Asset)

        store_assets = [
            asset for asset in all_assets if asset.store_number == request.store_number
        ]

        if not store_assets:
            raise Tool.ExecutionError(f"Store not found: store_number='{request.store_number}'")

        if request.equipment_type:
            store_assets = [
                asset
                for asset in store_assets
                if asset.equipment_type.value == request.equipment_type
            ]

        asset_records = [
            {
                "id": asset.id,
                "name": asset.name,
                "serial_number": asset.serial_number,
                "asset_tag": asset.asset_tag,
                "status": asset.status.value,
                "equipment_type": asset.equipment_type.value,
                "equipment_category": asset.equipment_category.value,
                "manufacturer": asset.manufacturer,
                "model_number": asset.model_number,
                "warranty_expiration": asset.warranty_expiration.isoformat() if asset.warranty_expiration else None,
                "age_months": asset.age_months,
                "total_service_calls": asset.total_service_calls,
            }
            for asset in store_assets
        ]

        return GetStoreAssetsOutput(assets=asset_records)
