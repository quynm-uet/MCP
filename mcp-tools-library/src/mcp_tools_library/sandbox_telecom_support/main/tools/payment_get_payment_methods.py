from typing import Type, Optional, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PaymentMethod, BillingAccount


class GetPaymentMethodsInput(BaseModel):
    """Input model for get_payment_methods tool."""

    billing_account_id: str = Field(
        ...,
        description="Billing account identifier",
        examples=["BILL-12345678"]
    )
    is_active: Optional[bool] = Field(
        None,
        description="Filter by active status",
        examples=[True]
    )


class GetPaymentMethodsOutput(BaseModel):
    """Output model for get_payment_methods tool."""

    model_config = ConfigDict(extra='forbid')

    payment_methods: List[dict] = Field(
        ...,
        description="Array of payment method objects conforming to payment_methods table schema, each with id, billing_account_id, payment_method_type, is_primary, last_four_digits, expiration_month, expiration_year, billing_name, and is_active."
    )


class GetPaymentMethodsTool(Tool):
    """Tool for retrieving payment methods associated with a billing account."""

    @property
    def name(self) -> str:
        return "payment_get_payment_methods"

    @property
    def description(self) -> str:
        return (
            "Fetches all payment methods (credit cards, bank accounts) on file for a billing account, "
            "including primary payment method designation and payment method status."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetPaymentMethodsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetPaymentMethodsOutput

    async def run(self, db: InMemoryDatabase, request: GetPaymentMethodsInput) -> GetPaymentMethodsOutput:
        """Retrieve payment methods for a billing account."""

        # Verify billing account exists
        billing_account = db.get_by_id(BillingAccount, request.billing_account_id)
        if not billing_account:
            raise Tool.ExecutionError(f"Billing account not found")

        # Get all payment methods
        all_payment_methods = db.get_all(PaymentMethod)

        # Filter by billing_account_id
        matching_methods = [
            pm for pm in all_payment_methods
            if pm.billing_account_id == request.billing_account_id
        ]

        # Apply optional is_active filter
        if request.is_active is not None:
            matching_methods = [
                pm for pm in matching_methods
                if pm.is_active == request.is_active
            ]

        # Sort by is_primary descending, then created_at descending
        matching_methods.sort(
            key=lambda pm: (pm.is_primary, pm.created_at),
            reverse=True
        )

        # Convert to dicts
        payment_methods_data = [pm.model_dump() for pm in matching_methods]

        return GetPaymentMethodsOutput(payment_methods=payment_methods_data)
