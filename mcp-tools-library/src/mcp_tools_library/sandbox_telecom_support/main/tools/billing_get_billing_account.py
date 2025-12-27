"""Tool implementation for retrieving billing account details (spec-aligned mock)."""

from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import BillingAccount


class GetBillingAccountInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    billing_account_id: Optional[str] = Field(
        None,
        description="Unique identifier of the billing account to retrieve.",
        examples=["BILL-12345678"],
    )

    customer_profile_id: Optional[str] = Field(
        None,
        description=(
            "Customer profile identifier associated with the billing account. "
            "Used to retrieve the primary billing account for the specified customer."
        ),
        examples=["CUST-12345678"],
    )


class GetBillingAccountOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    billing_account: BillingAccount = Field(
        ...,
        description=(
            "Complete billing account object conforming to billing_accounts table schema "
            "with account_balance, current_balance, past_due_amount, billing_cycle, billing_day, "
            "and primary_payment_method_id."
        ),
    )


class GetBillingAccountTool(Tool):
    @property
    def name(self) -> str:
        return "billing_get_billing_account"

    @property
    def description(self) -> str:
        return (
            "Fetches billing account information from the billing system using billing account ID or customer profile ID. "
            "Returns account balances, billing cycle details, and primary payment method reference."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetBillingAccountInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetBillingAccountOutput

    async def run(
        self, db: InMemoryDatabase, request: GetBillingAccountInput
    ) -> GetBillingAccountOutput:
        try:
            matching_account: Optional[BillingAccount] = None

            if request.billing_account_id:
                matching_account = db.get_by_id(BillingAccount, request.billing_account_id)

            elif request.customer_profile_id:
                for account in db.get_all(BillingAccount):
                    if account.customer_profile_id == request.customer_profile_id:
                        matching_account = account
                        break

            if not matching_account:
                raise Tool.ExecutionError("Billing account not found with provided identifiers.")

            return GetBillingAccountOutput(billing_account=matching_account)

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to retrieve billing account: {e}")
