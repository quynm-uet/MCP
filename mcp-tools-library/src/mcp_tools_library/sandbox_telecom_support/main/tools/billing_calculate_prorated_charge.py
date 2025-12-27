from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import Plan


class CalculateProratedChargeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    old_plan_id: str = Field(
        ...,
        description="Identifier of the current service plan before the change.",
        examples=["PLAN-12345678"],
    )

    new_plan_id: str = Field(
        ...,
        description="Identifier of the new service plan after the change.",
        examples=["PLAN-87654321"],
    )

    billing_period_start: str = Field(
        ...,
        description=(
            "Start date and time of the billing period during which the plan change occurs. "
            "Expected in ISO 8601 format."
        ),
        examples=["2024-11-01T00:00:00Z"],
    )

    billing_period_end: str = Field(
        ...,
        description=(
            "End date and time of the billing period during which the plan change occurs. "
            "Expected in ISO 8601 format."
        ),
        examples=["2024-11-30T23:59:59Z"],
    )

    change_effective_date: str = Field(
        ...,
        description=(
            "Date and time when the plan change becomes effective within the billing period. "
            "Used to calculate prorated charges for both old and new plans."
        ),
        examples=["2024-11-15T00:00:00Z"],
    )


class CalculateProratedChargeOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prorated_amount: Decimal = Field(
        ...,
        description="Calculated prorated charge amount in dollars. Positive for upgrades, negative for downgrades.",
    )
    old_plan_portion: Decimal = Field(
        ...,
        description="Prorated amount for the portion of billing period using old plan.",
    )
    new_plan_portion: Decimal = Field(
        ...,
        description="Prorated amount for the portion of billing period using new plan.",
    )


class CalculateProratedChargeTool(Tool):
    @property
    def name(self) -> str:
        return "billing_calculate_prorated_charge"

    @property
    def description(self) -> str:
        return (
            "Calculates the prorated amount that should be charged when a plan change occurs during an active billing period. "
            "Takes into account the old plan price, new plan price, billing cycle dates, and effective date of change."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CalculateProratedChargeInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CalculateProratedChargeOutput

    async def run(
        self, db: InMemoryDatabase, request: CalculateProratedChargeInput
    ) -> CalculateProratedChargeOutput:
        try:
            billing_start = datetime.fromisoformat(
                request.billing_period_start.replace("Z", "+00:00")
            )
            billing_end = datetime.fromisoformat(
                request.billing_period_end.replace("Z", "+00:00")
            )
            change_date = datetime.fromisoformat(
                request.change_effective_date.replace("Z", "+00:00")
            )

            if not (billing_start <= change_date <= billing_end):
                raise Tool.ExecutionError(
                    "Invalid date parameters (effective date outside billing period)."
                )

            old_plan = db.get_by_id(Plan, request.old_plan_id)
            new_plan = db.get_by_id(Plan, request.new_plan_id)
            if not old_plan or not new_plan:
                raise Tool.ExecutionError("One or both plan IDs not found.")

            total_days = Decimal((billing_end - billing_start).days + 1)
            days_before = Decimal((change_date - billing_start).days)
            days_after = Decimal((billing_end - change_date).days + 1)

            old_plan_portion_raw = (old_plan.monthly_price * days_before) / total_days
            new_plan_portion_raw = (new_plan.monthly_price * days_after) / total_days

            old_plan_portion = old_plan_portion_raw.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            new_plan_portion = new_plan_portion_raw.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            prorated_amount = (new_plan_portion_raw - old_plan_portion_raw).quantize(
                Decimal('0.01'), rounding=ROUND_HALF_UP
            )

            return CalculateProratedChargeOutput(
                prorated_amount=prorated_amount,
                old_plan_portion=old_plan_portion,
                new_plan_portion=new_plan_portion,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to calculate prorated charge: {e}")
