from datetime import datetime, timezone
from decimal import Decimal
from typing import Type, Optional

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import ProductDisposition

FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class CreateProductDispositionInput(BaseModel):
    """Input model for creating a product disposition record."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number where the disposition occurred.",
        examples=["STR-00001234"],
    )
    case_id: Optional[str] = Field(
        None,
        description="Optional case identifier linked to the disposition.",
        examples=["500Xx000004ABC1"],
    )
    products: str = Field(
        ...,
        description="Description of disposed products.",
        examples=["Dairy products, prepared sandwiches"],
    )
    reason: str = Field(
        ...,
        description="Reason for product disposal.",
        examples=["Temperature deviation >4 hours"],
    )
    quantity: int = Field(
        ...,
        description="Quantity of disposed items.",
        examples=[25],
    )
    estimated_value: Optional[Decimal] = Field(
        None,
        description="Estimated monetary value of disposed products.",
        examples=[150.00],
    )


class CreateProductDispositionOutput(BaseModel):
    """Output model for product disposition creation."""

    model_config = ConfigDict(extra="forbid")

    disposition_id: str = Field(
        ...,
        description="Generated disposition record ID.",
        examples=["DISP-000001"],
    )
    disposition_date: datetime = Field(
        ...,
        description="Timestamp when the disposition was recorded.",
    )


class CreateProductDispositionTool(Tool):
    """Record product disposal for food safety compliance."""

    @property
    def name(self) -> str:
        return "food_safety_api_create_product_disposition"

    @property
    def description(self) -> str:
        return (
            "Creates a record of product disposal due to food safety concerns "
            "such as temperature violations or contamination. Required for audit trail."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateProductDispositionInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateProductDispositionOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CreateProductDispositionInput,
    ) -> CreateProductDispositionOutput:

        existing_ids = {
            d.id for d in db.get_all(ProductDisposition)
        }

        counter = 1
        while True:
            disposition_id = f"DISP-{counter:06d}"
            if disposition_id not in existing_ids:
                break
            counter += 1

        disposition_date = FIXED_CURRENT_TIME

        disposition = ProductDisposition(
            id=disposition_id,
            store_number=request.store_number,
            case_id=request.case_id,
            products_disposed=request.products,
            reason=request.reason,
            quantity=request.quantity,
            estimated_value=request.estimated_value,
            disposition_date=disposition_date,
        )

        db.create(disposition)

        return CreateProductDispositionOutput(
            disposition_id=disposition_id,
            disposition_date=disposition_date,
        )
