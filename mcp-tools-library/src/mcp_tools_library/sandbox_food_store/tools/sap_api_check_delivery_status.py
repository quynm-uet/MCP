from typing import Optional, Type
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Delivery, DeliveryStatus


class CheckDeliveryStatusInput(BaseModel):
    """Input model for checking delivery status by tracking number."""

    model_config = ConfigDict(extra="forbid")

    tracking_number: str = Field(
        ...,
        description="Carrier tracking number.",
        examples=["1Z999AA10123456784"]
    )


class CheckDeliveryStatusOutput(BaseModel):
    """Output model for delivery tracking status."""

    model_config = ConfigDict(extra="forbid")

    status: DeliveryStatus = Field(
        ...,
        description="Current delivery status."
    )
    carrier: str = Field(
        ...,
        description="Carrier name."
    )
    eta: Optional[str] = Field(
        None,
        description="Estimated delivery datetime (ISO 8601)."
    )
    last_location: Optional[str] = Field(
        None,
        description="Last known shipment location."
    )


def _dt_to_iso(value: Optional[datetime]) -> Optional[str]:
    if value is None:
        return None
    return value.isoformat()


class CheckDeliveryStatusTool(Tool):
    """Retrieve current delivery tracking status."""

    @property
    def name(self) -> str:
        return "sap_api_check_delivery_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves current tracking status for a delivery by tracking number, "
            "including estimated arrival time and carrier updates."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CheckDeliveryStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CheckDeliveryStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CheckDeliveryStatusInput
    ) -> CheckDeliveryStatusOutput:
        deliveries = db.get_all(Delivery)

        for delivery in deliveries:
            if delivery.tracking_number == request.tracking_number:
                eta: Optional[str] = None

                if delivery.status == DeliveryStatus.DELIVERED:
                    eta = _dt_to_iso(delivery.actual_delivery_date)
                elif delivery.status in (
                    DeliveryStatus.IN_TRANSIT,
                    DeliveryStatus.SCHEDULED,
                ):
                    eta = _dt_to_iso(delivery.scheduled_date)

                last_location: Optional[str] = None
                if delivery.status == DeliveryStatus.IN_TRANSIT:
                    last_location = "Regional distribution center"

                return CheckDeliveryStatusOutput(
                    status=delivery.status,
                    carrier=delivery.carrier or "Unknown",
                    eta=eta,
                    last_location=last_location,
                )

        raise Tool.ExecutionError(
            f"Delivery with tracking_number '{request.tracking_number}' was not found."
        )
