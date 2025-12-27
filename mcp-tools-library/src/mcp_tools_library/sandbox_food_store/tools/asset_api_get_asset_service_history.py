from typing import Type, List

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Asset, WorkOrder


class GetAssetServiceHistoryInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(
        ...,
        description=(
            "Unique asset identifier. "
            "Used to retrieve full details for a specific piece of equipment."
        ),
        examples=["AST-00012345"],
    )


class GetAssetServiceHistoryOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    service_history: List[dict] = Field(
        ...,
        description="Array of work_orders records for this asset with id, work_type, status, completed_date, actual_cost.",
    )


class GetAssetServiceHistoryTool(Tool):

    @property
    def name(self) -> str:
        return "asset_api_get_asset_service_history"

    @property
    def description(self) -> str:
        return "Retrieves all past work orders, repairs, and associated costs for an asset to understand service patterns."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetAssetServiceHistoryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetAssetServiceHistoryOutput

    async def run(
        self, db: InMemoryDatabase, request: GetAssetServiceHistoryInput
    ) -> GetAssetServiceHistoryOutput:

        asset = db.get_by_id(Asset, request.asset_id)
        if asset is None:
            raise Tool.ExecutionError(f"Asset not found: asset_id='{request.asset_id}'")

        all_work_orders = db.get_all(WorkOrder)
        asset_work_orders = [
            wo for wo in all_work_orders if wo.asset_id == request.asset_id
        ]

        asset_work_orders.sort(key=lambda wo: wo.created_date, reverse=True)

        service_records = [
            {
                "id": wo.id,
                "work_type": wo.work_type.value,
                "status": wo.status.value,
                "completed_date": wo.completed_date.isoformat() if wo.completed_date else None,
                "actual_cost": wo.actual_cost,
            }
            for wo in asset_work_orders
        ]

        return GetAssetServiceHistoryOutput(service_history=service_records)
