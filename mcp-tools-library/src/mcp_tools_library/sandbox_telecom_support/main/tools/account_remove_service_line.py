from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    AccountModification,
    DeviceInstallmentPlan,
    LineStatus,
    ModificationStatus,
    ServiceLine,
)


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class RemoveServiceLineInput(BaseModel):
    """Input for remove_service_line tool."""

    model_config = ConfigDict(
        extra="forbid",
    )

    line_id: str = Field(
        ...,
        description="Unique identifier of the service line to be cancelled.",
        examples=["LINE-12345678"],
    )

    cancellation_reason: Optional[str] = Field(
        None,
        description="Optional reason for cancelling the service line.",
        examples=["Customer requested cancellation"],
    )

    effective_date: Optional[str] = Field(
        None,
        description=(
            "ISO 8601 timestamp indicating when the service cancellation "
            "should take effect. If omitted, defaults to end of billing cycle."
        ),
        examples=["2024-12-01T00:00:00Z"],
    )


class RemoveServiceLineOutput(BaseModel):
    """Output for remove_service_line tool."""

    model_config = ConfigDict(
        extra="forbid",
    )

    modification_id: str = Field(
        ...,
        description="ID of the created account modification record.",
        examples=["MOD-00000042"],
    )

    early_termination_fee: Optional[Decimal] = Field(
        None,
        description="Calculated early termination fee if applicable.",
        examples=[Decimal("300.00")],
    )

    remaining_device_balance: Optional[Decimal] = Field(
        None,
        description="Remaining balance on active device installment plan, if any.",
        examples=[Decimal("450.00")],
    )


class RemoveServiceLineTool(Tool):
    """Tool implementation for removing a service line."""

    @property
    def name(self) -> str:
        return "account_remove_service_line"

    @property
    def description(self) -> str:
        return (
            "Cancels a service line, updating its status and creating an account modification record. "
            "Calculates early termination fees if applicable and handles device installment plan balances."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return RemoveServiceLineInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return RemoveServiceLineOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: RemoveServiceLineInput,
    ) -> RemoveServiceLineOutput:
        """Remove a service line."""
        try:
            service_line = db.get_by_id(ServiceLine, request.line_id)
            if not service_line:
                raise Tool.ExecutionError(f"Service line not found: {request.line_id}")

            if service_line.line_status not in {
                LineStatus.active,
                LineStatus.suspended,
            }:
                raise Tool.ExecutionError(
                    f"Service line cannot be cancelled. "
                    f"Current status: {service_line.line_status.value}"
                )

            early_termination_fee: Optional[Decimal] = None
            if service_line.contract_end_date:
                days_remaining = (
                    service_line.contract_end_date - datetime.now(timezone.utc)
                ).days
                if days_remaining > 0:
                    months_remaining = days_remaining // 30
                    if months_remaining > 0:
                        early_termination_fee = Decimal("150.00") * months_remaining

            remaining_device_balance: Optional[Decimal] = None
            for dip in db.get_all(DeviceInstallmentPlan):
                if dip.line_id == request.line_id and dip.remaining_balance > 0:
                    remaining_device_balance = dip.remaining_balance
                    break

            existing_ids = {m.id for m in db.get_all(AccountModification)}
            counter = 0
            while True:
                modification_id = f"MOD-{counter:08d}"
                if modification_id not in existing_ids:
                    break
                counter += 1

            effective_date = request.effective_date
            if not effective_date:
                effective_date = (
                    FIXED_CURRENT_TIME + timedelta(days=30)
                ).isoformat()

            modification = AccountModification(
                id=modification_id,
                billing_account_id=service_line.billing_account_id,
                customer_profile_id=service_line.customer_profile_id,
                line_id=request.line_id,
                modification_type="Service Cancellation",
                modification_status=ModificationStatus.PENDING,
                old_plan_id=service_line.plan_id,
                effective_date=datetime.fromisoformat(
                    effective_date.replace("Z", "+00:00")
                ),
                early_termination_fee=early_termination_fee,
                requires_approval=False,
                approved_by=None,
                approved_at=None,
                completed_at=None,
                created_at=FIXED_CURRENT_TIME,
                updated_at=FIXED_CURRENT_TIME,
            )
            db.create(modification)

            service_line.line_status = LineStatus.cancelled
            service_line.updated_at = FIXED_CURRENT_TIME
            db.update(service_line)

            return RemoveServiceLineOutput(
                modification_id=modification_id,
                early_termination_fee=early_termination_fee,
                remaining_device_balance=remaining_device_balance,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(
                f"Failed to remove service line: {str(e)}"
            )
