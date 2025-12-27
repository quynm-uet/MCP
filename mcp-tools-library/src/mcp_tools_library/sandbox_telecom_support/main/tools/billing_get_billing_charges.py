"""Tool implementation for retrieving billing charges."""

from datetime import datetime, timezone
from typing import List, Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import BillingAccount, BillingCharge, ChargeType


class GetBillingChargesInput(BaseModel):
    """Input for get_billing_charges tool."""

    model_config = ConfigDict(extra="forbid")

    billing_account_id: str = Field(
        ...,
        description="Unique identifier of the billing account for which charges are retrieved.",
        examples=["BILL-12345678"],
    )

    line_id: Optional[str] = Field(
        None,
        description=(
            "Service line identifier to filter charges related to a specific line. "
            "If not provided, charges for all lines under the billing account are returned."
        ),
        examples=["LINE-12345678"],
    )

    charge_type: Optional[ChargeType] = Field(
        None,
        description=(
            "Type of charge to filter results, such as monthly service charges, "
            "one-time fees, or usage-based charges."
        ),
        examples=[ChargeType.MONTHLY_SERVICE_CHARGE],
    )

    start_date: Optional[str] = Field(
        None,
        description=(
            "Start of the date range (inclusive) for which billing charges are retrieved. "
            "Expected in ISO 8601 format."
        ),
        examples=["2024-01-01T00:00:00Z"],
    )

    end_date: Optional[str] = Field(
        None,
        description=(
            "End of the date range (inclusive) for which billing charges are retrieved. "
            "Expected in ISO 8601 format."
        ),
        examples=["2024-12-31T23:59:59Z"],
    )


class GetBillingChargesOutput(BaseModel):
    """Output for get_billing_charges tool."""

    model_config = ConfigDict(extra="forbid")

    charges: List[BillingCharge] = Field(
        ...,
        description="Array of billing charge objects conforming to billing_charges table schema, each with id, "
                    "billing_account_id, line_id, charge_type, amount, description, billing_period_start, billing_period_end, and charged_at.",
    )


class GetBillingChargesTool(Tool):
    """Tool implementation for retrieving billing charges."""

    @property
    def name(self) -> str:
        return "billing_get_billing_charges"

    @property
    def description(self) -> str:
        return (
            "Fetches billing charges from the billing system for a specific billing account, optionally filtered by date range, line ID, or charge type. "
            "Returns detailed charge information including amounts, descriptions, and billing periods."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetBillingChargesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetBillingChargesOutput

    async def run(
        self, db: InMemoryDatabase, request: GetBillingChargesInput
    ) -> GetBillingChargesOutput:
        """Retrieve billing charges."""
        try:
            billing_account = db.get_by_id(BillingAccount, request.billing_account_id)
            if not billing_account:
                raise Tool.ExecutionError("Billing account not found.")

            all_charges = db.get_all(BillingCharge)

            matching_charges = [c for c in all_charges if c.billing_account_id == request.billing_account_id]

            if request.line_id:
                matching_charges = [c for c in matching_charges if c.line_id == request.line_id]

            if request.charge_type:
                matching_charges = [c for c in matching_charges if c.charge_type == request.charge_type]

            if request.start_date or request.end_date:
                start_dt = datetime.fromisoformat(request.start_date.replace("Z", "+00:00")) if request.start_date else datetime.min.replace(tzinfo=timezone.utc)
                end_dt = datetime.fromisoformat(request.end_date.replace("Z", "+00:00")) if request.end_date else datetime.max.replace(tzinfo=timezone.utc)

                filtered_charges = []
                for c in matching_charges:
                    charged_at = c.charged_at
                    if charged_at.tzinfo is None:
                        charged_at = charged_at.replace(tzinfo=timezone.utc)
                    if start_dt <= charged_at <= end_dt:
                        filtered_charges.append(c)
                matching_charges = filtered_charges

            matching_charges.sort(key=lambda c: c.charged_at, reverse=True)

            return GetBillingChargesOutput(
                charges=matching_charges
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            error_message = f"Failed to retrieve billing charges: {str(e)}"
            raise Tool.ExecutionError(error_message)
