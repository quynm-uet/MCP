from typing import Type, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PaymentMethod, BillingAccount, PaymentMethodType


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class AddPaymentMethodInput(BaseModel):
    """Input model for add_payment_method tool."""

    model_config = ConfigDict(extra="forbid")

    billing_account_id: str = Field(
        ...,
        description="Billing account identifier",
        examples=["BILL-12345678"],
    )
    payment_method_type: PaymentMethodType = Field(
        ...,
        description="Type of payment method",
        examples=["Credit Card"],
    )
    last_four_digits: Optional[str] = Field(
        None,
        description="Last four digits of card/account",
        examples=["1234"],
    )
    expiration_month: Optional[int] = Field(
        None,
        description="Expiration month (1-12)",
        examples=[12],
    )
    expiration_year: Optional[int] = Field(
        None,
        description="Expiration year (YYYY)",
        examples=[2025],
    )
    billing_name: Optional[str] = Field(
        None,
        description="Name on payment method",
        examples=["John Doe"],
    )
    is_primary: bool = Field(
        False,
        description="Whether this should be the primary payment method",
        examples=[False],
    )


class AddPaymentMethodOutput(BaseModel):
    """Output model for add_payment_method tool."""

    model_config = ConfigDict(extra="forbid")

    payment_method_id: str = Field(
        ...,
        description="ID of the created payment method record.",
    )


class AddPaymentMethodTool(Tool):
    """Tool for adding a new payment method to a billing account."""

    @property
    def name(self) -> str:
        return "payment_add_payment_method"

    @property
    def description(self) -> str:
        return (
            "Creates a new payment method record for a billing account. Payment method details are stored securely. "
            "The new payment method can be set as primary if specified."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return AddPaymentMethodInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return AddPaymentMethodOutput

    async def run(self, db: InMemoryDatabase, request: AddPaymentMethodInput) -> AddPaymentMethodOutput:
        """Add a new payment method to a billing account."""

        billing_account = db.get_by_id(BillingAccount, request.billing_account_id)
        if not billing_account:
            raise Tool.ExecutionError("Billing account not found.")

        # Hard guard: If expiration_month and expiration_year provided, verify card is not expired.
        if request.expiration_month is not None and request.expiration_year is not None:
            if request.expiration_month < 1 or request.expiration_month > 12:
                raise Tool.ExecutionError("Invalid payment method data (e.g., expired card, invalid expiration date).")

            now = datetime.utcnow()
            current_year = now.year
            current_month = now.month

            # "must be in future" -> reject current month as well
            if (request.expiration_year, request.expiration_month) <= (current_year, current_month):
                raise Tool.ExecutionError("Invalid payment method data (e.g., expired card, invalid expiration date).")

        # Minimal ID generation aligned with example style "PAYM-12345678" (8 digits).
        existing = db.get_all(PaymentMethod)
        counter = 1
        while True:
            new_id = f"PAYM-{counter:08d}"
            if not any(pm.id == new_id for pm in existing):
                break
            counter += 1

        if request.is_primary:
            for pm in db.get_all(PaymentMethod):
                if pm.billing_account_id == request.billing_account_id and pm.is_primary:
                    pm.is_primary = False
                    pm.updated_at = str(FIXED_CURRENT_TIME)
                    db.update(pm)

            billing_account.primary_payment_method_id = new_id
            billing_account.updated_at = FIXED_CURRENT_TIME
            db.update(billing_account)

        new_payment_method = PaymentMethod(
            id=new_id,
            billing_account_id=request.billing_account_id,
            payment_method_type=request.payment_method_type,
            is_primary=request.is_primary,
            last_four_digits=request.last_four_digits,
            expiration_month=request.expiration_month,
            expiration_year=request.expiration_year,
            billing_name=request.billing_name,
            is_active=True,
            created_at=str(FIXED_CURRENT_TIME),
            updated_at=str(FIXED_CURRENT_TIME),
        )

        db.create(new_payment_method)

        return AddPaymentMethodOutput(payment_method_id=new_id)