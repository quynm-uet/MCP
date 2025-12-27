from typing import Optional, Type
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool, InMemoryDatabase

from ..models import (
    Device,
    DeviceCondition,
    DeviceInstallmentPlan,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class CalculateTradeInValueInput(BaseModel):
    """Input model for calculating device trade-in value."""

    model_config = ConfigDict(extra="forbid")

    device_id: str = Field(
        ...,
        description="Unique identifier of the device to evaluate for trade-in.",
        examples=["DEV-00000001"],
    )

    device_condition: Optional[DeviceCondition] = Field(
        None,
        description=(
            "Current physical condition of the device. "
            "If not provided, device condition from records is used."
        ),
        examples=[DeviceCondition.good],
    )


class CalculateTradeInValueOutput(BaseModel):
    """Output model for calculating device trade-in value."""

    model_config = ConfigDict(extra="forbid")

    trade_in_value: float = Field(
        ...,
        description="Calculated trade-in value in USD. Zero if not eligible.",
        examples=[250.0],
    )

    is_eligible: bool = Field(
        ...,
        description="Whether the device is eligible for trade-in.",
        examples=[True],
    )

    eligibility_reason: Optional[str] = Field(
        None,
        description="Reason explaining why the device is not eligible for trade-in.",
        examples=["Device has active installment plan"],
    )


class CalculateTradeInValueTool(Tool):
    """Calculate trade-in value for a device."""

    @property
    def name(self) -> str:
        return "device_calculate_trade_in_value"

    @property
    def description(self) -> str:
        return (
            "Calculates the estimated trade-in value for a device considering device model, purchase date (age), "
            "and current condition. Used for device upgrade scenarios where customers want to trade in their current device."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CalculateTradeInValueInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CalculateTradeInValueOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CalculateTradeInValueInput,
    ) -> CalculateTradeInValueOutput:

        device = next(
            (d for d in db.get_all(Device) if d.device_id == request.device_id),
            None,
        )

        if device is None:
            raise Tool.ExecutionError("Device not found")

        # Hard guard: Check if device has active installment plan with remaining balance
        for installment_plan in db.get_all(DeviceInstallmentPlan):
            if installment_plan.device_id == request.device_id and installment_plan.remaining_balance > 0:
                return CalculateTradeInValueOutput(
                    trade_in_value=0.0,
                    is_eligible=False,
                    eligibility_reason="Device has active installment plan",
                )

        if request.device_condition is not None:
            condition = request.device_condition
        else:
            condition = DeviceCondition(device.device_condition)

        if condition in {DeviceCondition.poor, DeviceCondition.damaged}:
            return CalculateTradeInValueOutput(
                trade_in_value=0.0,
                is_eligible=False,
                eligibility_reason="Device condition too poor",
            )

        age_years = (
            (FIXED_CURRENT_TIME.date() - device.purchase_date.date()).days / 365
        )

        base_value = device.original_price * 0.4

        if age_years > 4:
            base_value *= 0.2
        elif age_years > 2:
            base_value *= 0.5

        if condition == DeviceCondition.good:
            multiplier = 1.0
        elif condition == DeviceCondition.fair:
            multiplier = 0.7
        else:
            multiplier = 1.0

        trade_in_value = round(base_value * multiplier, 2)

        return CalculateTradeInValueOutput(
            trade_in_value=trade_in_value,
            is_eligible=True,
            eligibility_reason=None,
        )
