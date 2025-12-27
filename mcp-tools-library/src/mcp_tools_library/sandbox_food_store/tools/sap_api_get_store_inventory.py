from typing import List, Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import InventoryLevel


class GetStoreInventoryInput(BaseModel):
    """Input model for retrieving store inventory levels."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"]
    )
    product_sku: Optional[str] = Field(
        None,
        description="Optional product SKU to filter inventory results.",
        examples=["SKU-ESPRESSO-BEANS-5LB"]
    )


class GetStoreInventoryOutput(BaseModel):
    """Output model containing inventory levels for a store."""

    model_config = ConfigDict(extra="forbid")

    inventory_items: List[InventoryLevel] = Field(
        ...,
        description=(
            "List of inventory records including product SKU, name, "
            "current quantity, minimum threshold, criticality, and last update time."
        )
    )


class GetStoreInventoryTool(Tool):
    """Retrieve current inventory levels for a store."""

    @property
    def name(self) -> str:
        return "sap_api_get_store_inventory"

    @property
    def description(self) -> str:
        return (
            "Retrieves current inventory quantities for a store, optionally filtered by product SKU. "
            "Returns stock levels, minimum thresholds, and criticality flags."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetStoreInventoryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetStoreInventoryOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetStoreInventoryInput
    ) -> GetStoreInventoryOutput:
        all_inventory = db.get_all(InventoryLevel)

        store_items = [
            item for item in all_inventory
            if item.store_number == request.store_number
        ]

        if not store_items:
            raise Tool.ExecutionError(
                f"Store '{request.store_number}' was not found or has no inventory records."
            )

        if request.product_sku:
            store_items = [
                item for item in store_items
                if item.product_sku == request.product_sku
            ]

        return GetStoreInventoryOutput(inventory_items=store_items)
