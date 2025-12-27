from typing import Type, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PaymentTransaction, BillingAccount, PaymentStatus


class GetPaymentHistoryInput(BaseModel):
    """Input model for get_payment_history tool."""

    billing_account_id: str = Field(
        ...,
        description="Billing account identifier",
        examples=["BILL-12345678"]
    )
    payment_status: Optional[PaymentStatus] = Field(
        None,
        description="Filter by payment status",
        examples=["Paid"]
    )
    start_date: Optional[str] = Field(
        None,
        description="Start date for filtering (ISO 8601)",
        examples=["2024-01-01T00:00:00Z"]
    )
    end_date: Optional[str] = Field(
        None,
        description="End date for filtering (ISO 8601)",
        examples=["2024-12-31T23:59:59Z"]
    )


class GetPaymentHistoryOutput(BaseModel):
    """Output model for get_payment_history tool."""

    model_config = ConfigDict(extra='forbid')

    transactions: List[dict] = Field(
        ...,
        description="Array of payment transaction objects conforming to payment_transactions table schema, each with id, billing_account_id, payment_method_id, amount, payment_status, transaction_type, failure_reason, processed_at, and created_at."
    )


class GetPaymentHistoryTool(Tool):
    """Tool for retrieving payment transaction history for a billing account."""

    @property
    def name(self) -> str:
        return "payment_get_payment_history"

    @property
    def description(self) -> str:
        return (
            "Fetches payment transaction records for a billing account, optionally filtered by date range "
            "or payment status. Returns transaction details including amounts, payment methods used, and "
            "processing status."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetPaymentHistoryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetPaymentHistoryOutput

    async def run(self, db: InMemoryDatabase, request: GetPaymentHistoryInput) -> GetPaymentHistoryOutput:
        """Retrieve payment history for a billing account."""

        # Verify billing account exists
        billing_account = db.get_by_id(BillingAccount, request.billing_account_id)
        if not billing_account:
            raise Tool.ExecutionError(f"Billing account not found")

        # Get all payment transactions
        all_transactions = db.get_all(PaymentTransaction)

        # Filter by billing_account_id
        matching_transactions = [
            tx for tx in all_transactions
            if tx.billing_account_id == request.billing_account_id
        ]

        # Apply optional payment_status filter
        if request.payment_status is not None:
            matching_transactions = [
                tx for tx in matching_transactions
                if tx.payment_status == request.payment_status
            ]

        # Apply optional date range filter
        if request.start_date is not None:
            start_dt = datetime.fromisoformat(request.start_date.replace('Z', '+00:00'))
            matching_transactions = [
                tx for tx in matching_transactions
                if datetime.fromisoformat(tx.created_at.replace('Z', '+00:00')) >= start_dt
            ]

        if request.end_date is not None:
            end_dt = datetime.fromisoformat(request.end_date.replace('Z', '+00:00'))
            matching_transactions = [
                tx for tx in matching_transactions
                if datetime.fromisoformat(tx.created_at.replace('Z', '+00:00')) <= end_dt
            ]

        # Sort by created_at descending
        matching_transactions.sort(
            key=lambda tx: tx.created_at,
            reverse=True
        )

        # Convert to dicts
        transactions_data = [tx.model_dump() for tx in matching_transactions]

        return GetPaymentHistoryOutput(transactions=transactions_data)
