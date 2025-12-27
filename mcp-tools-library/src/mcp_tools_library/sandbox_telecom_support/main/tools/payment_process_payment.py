from typing import Type, Optional
from datetime import datetime, timezone
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PaymentTransaction, PaymentMethod, BillingAccount, PaymentStatus


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class ProcessPaymentInput(BaseModel):
    """Input model for process_payment tool."""

    model_config = ConfigDict(extra="forbid")

    billing_account_id: str = Field(
        ...,
        description="Billing account identifier",
        examples=["BILL-12345678"],
    )
    payment_method_id: str = Field(
        ...,
        description="Payment method identifier",
        examples=["PAYM-12345678"],
    )
    amount: Decimal = Field(
        ...,
        description="Payment amount",
        examples=["75.50"],
    )
    transaction_type: str = Field(
        ...,
        description="Type of transaction",
        examples=["One-time Payment"],
    )


class ProcessPaymentOutput(BaseModel):
    """Output model for process_payment tool."""

    model_config = ConfigDict(extra="forbid")

    transaction_id: str = Field(
        ...,
        description="ID of the created payment transaction record.",
    )
    payment_status: PaymentStatus = Field(
        ...,
        description="Status of the payment transaction (Paid, Pending, or Failed).",
    )
    updated_account_balance: Optional[Decimal] = Field(
        None,
        description="New account balance after successful payment.",
    )
    failure_reason: Optional[str] = Field(
        None,
        description="Reason for payment failure if status is Failed.",
    )


class ProcessPaymentTool(Tool):
    """Tool for processing a one-time payment for a billing account."""

    @property
    def name(self) -> str:
        return "payment_process_payment"

    @property
    def description(self) -> str:
        return (
            "Processes a payment transaction for a billing account using a specified payment method. "
            "Updates billing account balance and creates payment transaction record. Handles payment "
            "failures and retries."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return ProcessPaymentInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ProcessPaymentOutput

    async def run(self, db: InMemoryDatabase, request: ProcessPaymentInput) -> ProcessPaymentOutput:
        """Process a one-time payment for a billing account."""

        # Hard guard: amount must be positive
        if request.amount <= 0:
            raise Tool.ExecutionError("Invalid payment amount (must be positive) or payment method inactive/expired.")

        # Verify billing account exists
        billing_account = db.get_by_id(BillingAccount, request.billing_account_id)
        if not billing_account:
            raise Tool.ExecutionError("Billing account or payment method not found.")

        # Verify payment method exists
        payment_method = db.get_by_id(PaymentMethod, request.payment_method_id)
        if not payment_method:
            raise Tool.ExecutionError("Billing account or payment method not found.")

        # Verify payment method is active
        if not payment_method.is_active:
            raise Tool.ExecutionError("Invalid payment amount (must be positive) or payment method inactive/expired.")

        # Check if card is expired (if expiration date exists) - must be in future
        if payment_method.expiration_month is not None and payment_method.expiration_year is not None:
            now = FIXED_CURRENT_TIME
            if (payment_method.expiration_year, payment_method.expiration_month) <= (now.year, now.month):
                raise Tool.ExecutionError("Invalid payment amount (must be positive) or payment method inactive/expired.")

        # Generate TRAN-########
        existing = db.get_all(PaymentTransaction)
        counter = 1
        while True:
            transaction_id = f"TRAN-{counter:08d}"
            if not any(tx.id == transaction_id for tx in existing):
                break
            counter += 1

        # Create payment transaction record with payment_status='Pending'
        new_transaction = PaymentTransaction(
            id=transaction_id,
            billing_account_id=request.billing_account_id,
            payment_method_id=request.payment_method_id,
            amount=request.amount,
            payment_status=PaymentStatus.PENDING,
            transaction_type=request.transaction_type,
            failure_reason=None,
            processed_at=None,
            created_at=str(FIXED_CURRENT_TIME),
            updated_at=str(FIXED_CURRENT_TIME),
        )
        db.create(new_transaction)

        # Simulate payment processing (deterministic 90% success, 10% failure)
        hash_value = sum(ord(c) for c in transaction_id)
        payment_succeeded = (hash_value % 10) != 0  # 90% success rate

        failure_reasons = ["Insufficient funds", "Card declined"]

        if payment_succeeded:
            # Payment succeeded
            new_transaction.payment_status = PaymentStatus.PAID
            new_transaction.processed_at = str(FIXED_CURRENT_TIME)
            new_transaction.updated_at = str(FIXED_CURRENT_TIME)
            db.update(new_transaction)

            # Update billing account balance
            billing_account.current_balance = Decimal(str(billing_account.current_balance)) - request.amount
            billing_account.account_balance = billing_account.current_balance

            # Update past_due_amount if applicable
            if billing_account.past_due_amount > 0:
                past_due = Decimal(str(billing_account.past_due_amount))
                if past_due <= request.amount:
                    billing_account.past_due_amount = Decimal("0")
                else:
                    billing_account.past_due_amount = past_due - request.amount

            billing_account.updated_at = FIXED_CURRENT_TIME
            db.update(billing_account)

            return ProcessPaymentOutput(
                transaction_id=transaction_id,
                payment_status=new_transaction.payment_status,
                updated_account_balance=Decimal(str(billing_account.current_balance)),
                failure_reason=None,
            )

        # Payment failed
        new_transaction.payment_status = PaymentStatus.FAILED
        new_transaction.failure_reason = failure_reasons[hash_value % len(failure_reasons)]
        new_transaction.processed_at = None
        new_transaction.updated_at = str(FIXED_CURRENT_TIME)
        db.update(new_transaction)

        return ProcessPaymentOutput(
            transaction_id=transaction_id,
            payment_status=new_transaction.payment_status,
            updated_account_balance=None,
            failure_reason=new_transaction.failure_reason,
        )