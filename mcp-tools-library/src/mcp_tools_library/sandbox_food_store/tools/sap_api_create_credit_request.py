from decimal import Decimal
from typing import List, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Delivery, DeliveryIssueType


class CreditLineItem(BaseModel):
    """Single line item for credit request."""

    model_config = ConfigDict(extra="forbid")

    sku: str = Field(
        ...,
        description="Product SKU."
    )
    quantity: int = Field(
        ...,
        ge=1,
        description="Quantity affected by the delivery issue."
    )
    reason: str = Field(
        ...,
        description="Reason for credit on this line item."
    )


class CreateCreditRequestInput(BaseModel):
    """Input model for creating a credit request."""

    model_config = ConfigDict(extra="forbid")

    po_number: str = Field(
        ...,
        description="Purchase order number.",
        examples=["PO-00010003"],
    )

    line_items: List[CreditLineItem] = Field(
        ...,
        description="List of affected line items included in the credit request.",
        examples=[
            [
                {
                    "sku": "SKU-ESPRESSO-BEANS-5LB",
                    "quantity": 2,
                    "reason": "damaged",
                },
                {
                    "sku": "SKU-MILK-2L",
                    "quantity": 1,
                    "reason": "missing",
                },
            ]
        ],
    )

    reason: DeliveryIssueType = Field(
        ...,
        description="Overall delivery issue type.",
        examples=[
            "damaged_product",
            "short_shipment",
        ],
    )


class CreateCreditRequestOutput(BaseModel):
    """Output model for credit request creation."""

    model_config = ConfigDict(extra="forbid")

    credit_memo_id: str = Field(
        ...,
        description="Generated credit memo reference number."
    )
    credit_amount: Decimal = Field(
        ...,
        description="Calculated credit amount."
    )


class CreateCreditRequestTool(Tool):
    """Create a credit request for a delivery issue."""

    @property
    def name(self) -> str:
        return "sap_api_create_credit_request"

    @property
    def description(self) -> str:
        return (
            "Creates a credit memo request for delivery issues such as short shipments, damaged products, or wrong items. "
            "Links to the original PO."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateCreditRequestInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateCreditRequestOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CreateCreditRequestInput
    ) -> CreateCreditRequestOutput:
        deliveries = db.get_all(Delivery)

        delivery = next(
            (d for d in deliveries if d.po_number == request.po_number),
            None
        )

        if delivery is None:
            raise Tool.ExecutionError(
                f"Delivery with po_number '{request.po_number}' was not found."
            )

        if delivery.status == "cancelled":
            raise Tool.ExecutionError(
                f"Cannot create credit request for cancelled delivery '{request.po_number}'."
            )

        total_quantity = sum(item.quantity for item in request.line_items)

        credit_amount = Decimal(total_quantity * 10)

        delivery.credit_requested = True
        delivery.credit_amount = credit_amount
        delivery.issue_type = request.reason

        db.update(delivery)

        credit_memo_id = f"CRM-{request.po_number}"

        return CreateCreditRequestOutput(
            credit_memo_id=credit_memo_id,
            credit_amount=credit_amount,
        )
