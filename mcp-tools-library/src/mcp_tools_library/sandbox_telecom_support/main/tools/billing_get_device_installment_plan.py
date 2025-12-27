"""Tool implementation for retrieving device installment plan details (spec-aligned mock)."""

from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import BillingAccount, DeviceInstallmentPlan


class GetDeviceInstallmentPlanInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_id: Optional[str] = Field(
        None,
        description="Unique identifier of the device associated with the installment plan.",
        examples=["DEV-12345678"],
    )

    line_id: Optional[str] = Field(
        None,
        description=(
            "Service line identifier associated with the device installment plan. "
            "Used to retrieve the installment plan linked to a specific service line."
        ),
        examples=["LINE-12345678"],
    )

    billing_account_id: Optional[str] = Field(
        None,
        description=(
            "Billing account identifier associated with the device installment plan. "
            "Used to retrieve installment plans under a specific billing account."
        ),
        examples=["BILL-12345678"],
    )


class GetDeviceInstallmentPlanOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    installment_plan: Optional[DeviceInstallmentPlan] = Field(
        None,
        description="Device installment plan object conforming to device_installment_plans table schema with original_device_price, down_payment, monthly_payment_amount, total_paid, remaining_balance, installments_remaining, total_installments, and started_at. Null if no installment plan exists.",
    )


class GetDeviceInstallmentPlanTool(Tool):
    @property
    def name(self) -> str:
        return "billing_get_device_installment_plan"

    @property
    def description(self) -> str:
        return "Fetches device installment plan information for a specific device or line, " \
        "including original price, payment amounts, remaining balance, and installment details."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetDeviceInstallmentPlanInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetDeviceInstallmentPlanOutput

    async def run(self, db: InMemoryDatabase, request: GetDeviceInstallmentPlanInput) -> GetDeviceInstallmentPlanOutput:
        try:
            plans = db.get_all(DeviceInstallmentPlan)

            if request.device_id:
                matching = [p for p in plans if p.device_id == request.device_id]

            elif request.line_id:
                matching = [p for p in plans if p.line_id == request.line_id]

            elif request.billing_account_id:
                if not db.get_by_id(BillingAccount, request.billing_account_id):
                    raise Tool.ExecutionError("Billing account not found.")
                matching = [p for p in plans if p.billing_account_id == request.billing_account_id]

            else:
                raise Tool.ExecutionError("Device, line, or billing account not found.")

            if not matching:
                return GetDeviceInstallmentPlanOutput(installment_plan=None)

            matching.sort(key=lambda p: p.started_at, reverse=True)
            return GetDeviceInstallmentPlanOutput(installment_plan=matching[0])

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to retrieve device installment plan: {e}")
