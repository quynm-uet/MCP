"""Tool implementation for calculating early termination fee."""

from datetime import datetime, timezone
from typing import Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import (
    DeviceInstallmentPlan,
    ServiceLine,
    Plan,
)


class CalculateEarlyTerminationFeeInput(BaseModel):
    """Input for calculate_early_termination_fee tool."""

    model_config = ConfigDict(extra="forbid")

    line_id: str = Field(
        ...,
        description="Identifier of the service line being cancelled or modified.",
        examples=["LINE-12345678"],
    )

    cancellation_date: str = Field(
        ...,
        description="ISO 8601 timestamp representing the effective cancellation date.",
        examples=["2024-11-15T00:00:00Z"],
    )


class CalculateEarlyTerminationFeeOutput(BaseModel):
    """Output for calculate_early_termination_fee tool."""

    model_config = ConfigDict(extra="forbid")

    early_termination_fee: float = Field(
        ...,
        description=(
            "Calculated early termination fee amount. "
            "Zero if no active contract or contract already expired."
        ),
        examples=[300.0],
    )

    months_remaining: int = Field(
        ...,
        description="Number of full months remaining in the contract at cancellation date.",
        examples=[2],
    )

    has_device_discount: bool = Field(
        ...,
        description="Whether the customer received a discounted device tied to the contract.",
        examples=[True],
    )


class CalculateEarlyTerminationFeeTool(Tool):
    """Tool implementation for calculating early termination fee."""

    @property
    def name(self) -> str:
        return "account_calculate_early_termination_fee"

    @property
    def description(self) -> str:
        return (
            "Calculates the early termination fee based on contract terms, months remaining, and any device discounts received. "
            "Used for cancellations and plan downgrades that violate contract terms."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CalculateEarlyTerminationFeeInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CalculateEarlyTerminationFeeOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CalculateEarlyTerminationFeeInput,
    ) -> CalculateEarlyTerminationFeeOutput:
        """Calculate early termination fee."""
        try:
            service_line = db.get_by_id(ServiceLine, request.line_id)
            if not service_line:
                raise Tool.ExecutionError(
                    f"Service line not found: {request.line_id}"
                )

            cancellation_date = datetime.fromisoformat(
                request.cancellation_date.replace("Z", "+00:00")
            )

            months_remaining = 0
            early_termination_fee = 0.0

            if service_line.contract_end_date:
                contract_end = service_line.contract_end_date
                if contract_end.tzinfo is None:
                    contract_end = contract_end.replace(tzinfo=timezone.utc)

                days_remaining = (contract_end - cancellation_date).days
                if days_remaining > 0:
                    months_remaining = days_remaining // 30

            if months_remaining > 0:
                early_termination_fee = 150.0 * months_remaining

            has_device_discount = False
            for dip in db.get_all(DeviceInstallmentPlan):
                if dip.line_id == request.line_id:
                    has_device_discount = True
                    break

            return CalculateEarlyTerminationFeeOutput(
                early_termination_fee=early_termination_fee,
                months_remaining=months_remaining,
                has_device_discount=has_device_discount,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(
                f"Failed to calculate early termination fee: {str(e)}"
            )
