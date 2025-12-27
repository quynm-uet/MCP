from typing import Type
from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import (
    Device,
    DeviceStatus,
    ProtectionPlanStatus,
    WarrantyStatus,
    DeviceInventory,
)


class InitiateDeviceReplacementInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_id: str = Field(
        ...,
        description="Identifier of the device to be replaced.",
        examples=["DEV-00000001"],
    )

    replacement_reason: str = Field(
        ...,
        description="Reason for device replacement.",
        examples=["Manufacturing defect"],
    )

    replacement_device_id: str | None = Field(
        None,
        description="Optional specific replacement device identifier.",
        examples=["DEV-00000099"],
    )


class InitiateDeviceReplacementOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    replacement_order_id: str = Field(
        ...,
        description="Identifier of the created device replacement order or the new replacement device.",
        examples=["REP-00000001"],
    )

    replacement_cost: float = Field(
        ...,
        description=(
            "Cost charged for the device replacement. "
            "Zero for warranty replacements, may include a deductible for protection plan claims."
        ),
        examples=[0.0, 99.0],
    )

    requires_device_return: bool = Field(
        ...,
        description="Indicates whether the original device must be returned as part of the replacement process.",
        examples=[True],
    )


class InitiateDeviceReplacementTool(Tool):
    @property
    def name(self) -> str:
        return "device_initiate_device_replacement"

    @property
    def description(self) -> str:
        return "Creates a device replacement order for a device under warranty or protection plan. " \
        "Updates device status and creates replacement device assignment. " \
        "Handles warranty eligibility and protection plan coverage."

    @property
    def request_model(self) -> Type[BaseModel]:
        return InitiateDeviceReplacementInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return InitiateDeviceReplacementOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: InitiateDeviceReplacementInput,
    ) -> InitiateDeviceReplacementOutput:

        device = next(
            (d for d in db.get_all(Device) if d.device_id == request.device_id),
            None,
        )

        if device is None:
            raise Tool.ExecutionError("Device not found")

        has_warranty = device.warranty_status == WarrantyStatus.active
        has_plan = (
            device.device_protection_plan_status
            == ProtectionPlanStatus.active
        )

        if not has_warranty and not has_plan:
            raise Tool.ExecutionError("Device not eligible for replacement")

        if device.device_condition == "Damaged" and not has_plan:
            raise Tool.ExecutionError("Damage not covered by warranty")

        replacement_cost = 0.0 if has_warranty else 99.0

        if request.replacement_device_id:
            inventory = next(
                (
                    i for i in db.get_all(DeviceInventory)
                    if i.inventory_id == request.replacement_device_id
                    and i.quantity_available > 0
                ),
                None,
            )
            if inventory is None:
                raise Tool.ExecutionError("Replacement device not available")

            replacement_order_id = request.replacement_device_id
            inventory.quantity_available -= 1
        else:
            replacement_order_id = f"{device.device_id}-R"

        device.device_status = DeviceStatus.replaced

        return InitiateDeviceReplacementOutput(
            replacement_order_id=replacement_order_id,
            replacement_cost=replacement_cost,
            requires_device_return=True,
        )
