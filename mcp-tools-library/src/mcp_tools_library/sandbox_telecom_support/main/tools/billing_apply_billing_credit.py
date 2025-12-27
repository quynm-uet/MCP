from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Type

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase
from pydantic import BaseModel, ConfigDict, Field

from ..models import BillingAccount, BillingCharge, ChargeType

PREFIX_FOR_NEW_IDS = "CHRG-2"


class ApplyBillingCreditInput(BaseModel):
    """Input for billing.apply_billing_credit tool."""

    model_config = ConfigDict(extra="forbid")

    billing_account_id: str = Field(
        ...,
        description="Unique identifier of the billing account to which the credit will be applied.",
        examples=["BILL-12345678"],
    )

    amount: Decimal = Field(
        ...,
        description="Monetary amount of the billing credit to apply. Positive values represent a credit.",
        examples=["25.50"],
    )

    description: str = Field(
        ...,
        description=(
            "Human-readable description explaining the reason for applying the billing credit. "
            "This text typically appears on the customer's billing statement."
        ),
        examples=["Service credit for network outage on 2024-11-15"],
    )

    line_id: Optional[str] = Field(
        None,
        description=(
            "Optional service line identifier to associate the credit with a specific line. "
            "If not provided, the credit is applied at the billing account level."
        ),
        examples=["LINE-12345678"],
    )


class ApplyBillingCreditOutput(BaseModel):
    """Output for billing.apply_billing_credit tool."""

    model_config = ConfigDict(extra="forbid")

    charge_id: str = Field(..., description="ID of the created credit charge record.")
    updated_account_balance: Decimal = Field(
        ..., description="New account balance after credit application."
    )


class ApplyBillingCreditTool(Tool):
    """Apply a billing credit or adjustment to a billing account."""

    @property
    def name(self) -> str:
        return "billing_apply_billing_credit"

    @property
    def description(self) -> str:
        return (
            "Creates a credit/adjustment charge record for a billing account, typically used to correct billing errors "
            "or provide service credits. Stores the credit as a negative charge amount and updates account balance."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return ApplyBillingCreditInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ApplyBillingCreditOutput

    async def run(
        self, db: InMemoryDatabase, request: ApplyBillingCreditInput
    ) -> ApplyBillingCreditOutput:
        try:
            if request.amount <= 0:
                raise Tool.ExecutionError("Invalid amount (must be positive).")

            billing_account = db.get_by_id(BillingAccount, request.billing_account_id)
            if not billing_account:
                raise Tool.ExecutionError("Billing account not found.")

            existing_charges = db.get_all(BillingCharge)
            existing_ids = {c.id for c in existing_charges}
            i = 0
            while True:
                charge_id = f"{PREFIX_FOR_NEW_IDS}-{i:08d}"
                if charge_id not in existing_ids:
                    break
                i += 1

            now = datetime.now(timezone.utc)
            new_charge = BillingCharge(
                id=charge_id,
                billing_account_id=request.billing_account_id,
                line_id=request.line_id,
                charge_type=ChargeType.CREDIT_ADJUSTMENT,
                amount=-request.amount,
                description=request.description,
                charged_at=now,
                created_at=now,
            )
            db.create(new_charge)

            billing_account.account_balance -= request.amount
            billing_account.current_balance -= request.amount
            billing_account.updated_at = now
            db.update(billing_account)

            return ApplyBillingCreditOutput(
                charge_id=charge_id,
                updated_account_balance=billing_account.account_balance,
            )

        except Tool.ExecutionError:
            raise
        except Exception as e:
            raise Tool.ExecutionError(f"Failed to apply billing credit: {e}")
