from typing import Optional, Type, List

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import DeviceInventory, DeviceCategory


class GetDeviceInventoryInput(BaseModel):
    """Input model for retrieving device inventory."""

    model_config = ConfigDict(extra="forbid")

    device_model: Optional[str] = Field(
        None,
        description="Device model name to filter inventory records.",
        examples=["iPhone 15 Pro"],
    )

    device_category: Optional[DeviceCategory] = Field(
        None,
        description="Device category to filter inventory records.",
        examples=[DeviceCategory.smartphone],
    )

    is_active: Optional[bool] = Field(
        None,
        description="Whether the inventory item is currently active and available.",
        examples=[True],
    )


class GetDeviceInventoryOutput(BaseModel):
    """Output model for retrieving device inventory."""

    model_config = ConfigDict(extra="forbid")

    inventory_items: List[DeviceInventory] = Field(
        ...,
        description="List of matching device inventory items.",
    )


class GetDeviceInventoryTool(Tool):
    """Retrieve device inventory information."""

    @property
    def name(self) -> str:
        return "device_get_device_inventory"

    @property
    def description(self) -> str:
        return (
            "Fetches device inventory records showing available devices, quantities, and pricing. "
            "Used for device replacement, upgrade, or new device selection"
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetDeviceInventoryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetDeviceInventoryOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetDeviceInventoryInput,
    ) -> GetDeviceInventoryOutput:

        inventory = db.get_all(DeviceInventory)

        if request.device_model:
            inventory = [
                i for i in inventory
                if i.device_model == request.device_model
            ]

        if request.device_category:
            inventory = [
                i for i in inventory
                if DeviceCategory(i.device_category) == request.device_category
            ]

        if request.is_active is not None:
            inventory = [
                i for i in inventory
                if i.is_active == request.is_active
            ]

        inventory.sort(key=lambda i: i.device_model)

        return GetDeviceInventoryOutput(
            inventory_items=inventory,
        )
