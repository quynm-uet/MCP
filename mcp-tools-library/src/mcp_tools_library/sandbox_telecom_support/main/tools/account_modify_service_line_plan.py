"""Tool implementation for modifying service line plan."""

from datetime import datetime, timezone
from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    AccountModification,
    DeviceInstallmentPlan,
    ModificationStatus,
    Plan,
    ServiceLine,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class ModifyServiceLinePlanInput(BaseModel):
    """Input for modify_service_line_plan tool."""

    model_config = ConfigDict(
        extra="forbid",
    )

    line_id: str = Field(
        ...,
        description=(
            "Unique identifier of the service line whose plan should be modified."
        ),
        examples=["LINE-12345678"],
    )

    new_plan_id: str = Field(
        ...,
        description=(
            "Identifier of the new service plan to apply to the service line."
        ),
        examples=["PLAN-87654321"],
    )

    effective_date: Optional[str] = Field(
        None,
        description=(
            "ISO 8601 timestamp indicating when the plan change should take effect. "
            "If omitted and immediate_change is true, the current timestamp is used."
        ),
        examples=["2024-11-15T00:00:00Z"],
    )

    immediate_change: bool = Field(
        False,
        description=(
            "Whether the plan change should take effect immediately. "
            "If false, the change is scheduled for the next billing cycle."
        ),
        examples=[False],
    )


class ModifyServiceLinePlanOutput(BaseModel):
    """Output for modify_service_line_plan tool."""

    model_config = ConfigDict(
        extra="forbid",
    )

    modification_id: str = Field(
        ...,
        description="Identifier of the created account modification record.",
        examples=["MOD-00000001"],
    )

    prorated_amount: Optional[float] = Field(
        None,
        description=(
            "Calculated prorated charge resulting from an immediate plan change "
            "performed mid-billing-cycle."
        ),
        examples=[12.34],
    )

    early_termination_fee: Optional[float] = Field(
        None,
        description=(
            "Early termination fee charged if the service line is under an active contract "
            "that is terminated before its end date."
        ),
        examples=[300.0],
    )


class ModifyServiceLinePlanTool(Tool):
    """Tool implementation for modifying service line plan."""

    @property
    def name(self) -> str:
        return "account_modify_service_line_plan"

    @property
    def description(self) -> str:
        return (
            "Updates a service line to use a new plan, creating an account modification record. "
            "Handles plan upgrades, downgrades, and changes. May trigger proration calculations and contract considerations."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return ModifyServiceLinePlanInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ModifyServiceLinePlanOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: ModifyServiceLinePlanInput,
    ) -> ModifyServiceLinePlanOutput:
        try:
            service_line = db.get_by_id(ServiceLine, request.line_id)
            if service_line is None:
                raise Tool.ExecutionError(
                    f"Service line not found: {request.line_id}"
                )

            new_plan = db.get_by_id(Plan, request.new_plan_id)
            if new_plan is None:
                raise Tool.ExecutionError(
                    f"Plan not found: {request.new_plan_id}"
                )

            old_plan = db.get_by_id(Plan, service_line.plan_id)
            for dip in db.get_all(DeviceInstallmentPlan):
                if (
                    dip.line_id == service_line.line_id
                    and dip.remaining_balance > 0
                    and old_plan
                    and old_plan.monthly_price > new_plan.monthly_price
                ):
                    raise Tool.ExecutionError(
                        "Cannot downgrade plan while an active device installment plan exists."
                    )

            existing_ids = {m.id for m in db.get_all(AccountModification)}
            counter = 0
            while True:
                modification_id = f"MOD-{counter:08d}"
                if modification_id not in existing_ids:
                    break
                counter += 1

            prorated_amount: Optional[float] = None
            if request.immediate_change and old_plan:
                daily_diff = (
                    new_plan.monthly_price - old_plan.monthly_price
                ) / 30
                prorated_amount = float(round(daily_diff * 15, 2))

            early_termination_fee: Optional[float] = None
            if service_line.contract_end_date:
                days_remaining = (
                    service_line.contract_end_date
                    - datetime.now(timezone.utc)
                ).days
                if days_remaining > 0:
                    months_remaining = days_remaining // 30
                    if months_remaining > 0:
                        early_termination_fee = float(150 * months_remaining)

            effective_date = request.effective_date
            if request.immediate_change and not effective_date:
                effective_date = datetime.now(timezone.utc).isoformat()

            modification = AccountModification(
                id=modification_id,
                billing_account_id=service_line.billing_account_id,
                customer_profile_id=service_line.customer_profile_id,
                line_id=service_line.line_id,
                modification_type="Plan Change",
                modification_status=ModificationStatus.PENDING,
                old_plan_id=service_line.plan_id,
                new_plan_id=request.new_plan_id,
                effective_date=(
                    datetime.fromisoformat(
                        effective_date.replace("Z", "+00:00")
                    )
                    if effective_date
                    else None
                ),
                prorated_amount=prorated_amount,
                early_termination_fee=early_termination_fee,
                created_at=FIXED_CURRENT_TIME,
                updated_at=FIXED_CURRENT_TIME,
            )

            db.create(modification)

            service_line.plan_id = request.new_plan_id
            service_line.updated_at = FIXED_CURRENT_TIME
            db.update(service_line)

            return ModifyServiceLinePlanOutput(
                modification_id=modification_id,
                prorated_amount=prorated_amount,
                early_termination_fee=early_termination_fee,
            )

        except Tool.ExecutionError:
            raise
        except Exception as exc:
            raise Tool.ExecutionError(
                f"Failed to modify service line plan: {exc}"
            )
