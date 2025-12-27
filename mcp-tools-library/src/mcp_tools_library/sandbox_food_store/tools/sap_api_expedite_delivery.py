from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Delivery


class ExpediteDeliveryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    po_number: str = Field(
        ...,
        description="Purchase order number.",
        examples=["PO-00010001"],
    )

    reason: str = Field(
        ...,
        description="Justification for expedition request.",
        examples=[
            "Critical stock shortage",
            "Store out of essential items",
        ],
    )


class ExpediteDeliveryOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Whether expedition request was successful.",
        examples=[True, False],
    )

    original_eta: datetime = Field(
        ...,
        description="Original scheduled delivery datetime.",
        examples=["2025-01-20T10:00:00+00:00"],
    )

    new_eta: Optional[datetime] = Field(
        None,
        description="New delivery datetime if expedition succeeded.",
        examples=["2025-01-19T10:00:00+00:00"],
    )

    reason: Optional[str] = Field(
        None,
        description="Failure reason if expedition was not successful.",
        examples=[
            "already_in_transit",
            "carrier_unavailable",
            None,
        ],
    )

    expedition_fee: Optional[Decimal] = Field(
        None,
        description="Additional expedition fee if applicable.",
        examples=[49.99, None],
    )


class ExpediteDeliveryTool(Tool):

    @property
    def name(self) -> str:
        return "sap_api_expedite_delivery"

    @property
    def description(self) -> str:
        return "Attempts to expedite a scheduled delivery."

    @property
    def request_model(self) -> Type[BaseModel]:
        return ExpediteDeliveryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ExpediteDeliveryOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: ExpediteDeliveryInput,
    ) -> ExpediteDeliveryOutput:

        delivery = next(
            (d for d in db.get_all(Delivery) if d.po_number == request.po_number),
            None,
        )

        if delivery is None:
            raise Tool.ExecutionError(
                f"Purchase order '{request.po_number}' was not found."
            )

        status = (
            delivery.status.value
            if hasattr(delivery.status, "value")
            else delivery.status
        )

        original_eta = delivery.scheduled_date
        if original_eta.tzinfo is None:
            original_eta = original_eta.replace(tzinfo=timezone.utc)

        if status in ("delivered", "cancelled"):
            raise Tool.ExecutionError(
                f"Delivery '{request.po_number}' cannot be expedited."
            )

        if status == "in_transit":
            return ExpediteDeliveryOutput(
                success=False,
                original_eta=original_eta,
                new_eta=None,
                expedition_fee=None,
                reason="already_in_transit",
            )

        if status != "scheduled":
            raise Tool.ExecutionError(
                f"Delivery '{request.po_number}' is not eligible for expedition."
            )

        new_eta = original_eta - timedelta(days=1)

        updated_delivery = delivery.model_copy(
            update={
                "scheduled_date": new_eta,
            }
        )

        db.update(updated_delivery)

        return ExpediteDeliveryOutput(
            success=True,
            original_eta=original_eta,
            new_eta=new_eta,
            expedition_fee=Decimal("49.99"),
            reason=None,
        )
