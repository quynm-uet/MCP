from typing import Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Delivery


class GetDeliveryDetailsInput(BaseModel):
    """Input model for retrieving delivery details by purchase order number."""

    model_config = ConfigDict(extra="forbid")

    po_number: str = Field(
        ...,
        description="Purchase order number.",
        examples=["PO-00010001"]
    )


class GetDeliveryDetailsOutput(BaseModel):
    """Output model containing delivery details."""

    model_config = ConfigDict(extra="forbid")

    delivery_data: Delivery = Field(
        ...,
        description=(
            "Delivery record including id, po_number, store_number, status, "
            "scheduled_date, actual_delivery_date, carrier, tracking_number, "
            "total_items, items_received, issue_type, credit_requested, credit_amount."
        )
    )


class GetDeliveryDetailsTool(Tool):
    """Retrieve delivery details for a given purchase order."""

    @property
    def name(self) -> str:
        return "sap_api_get_delivery_details"

    @property
    def description(self) -> str:
        return (
            "Retrieves complete delivery information for a purchase order including items, "
            "quantities, scheduled date, actual delivery date, carrier, and current status."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetDeliveryDetailsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetDeliveryDetailsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetDeliveryDetailsInput
    ) -> GetDeliveryDetailsOutput:
        deliveries = db.get_all(Delivery)

        for delivery in deliveries:
            if delivery.po_number == request.po_number:
                return GetDeliveryDetailsOutput(delivery_data=delivery)

        raise Tool.ExecutionError(
            f"Delivery with po_number '{request.po_number}' was not found."
        )
