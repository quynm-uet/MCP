from datetime import datetime, timezone
from typing import List, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Delivery, DeliveryStatus


class DeliveryScheduleItem(BaseModel):
    """Simplified delivery schedule record."""

    model_config = ConfigDict(extra="forbid")

    po_number: str = Field(
        ...,
        description="Purchase order number.",
        examples=["PO-00010001"],
    )

    scheduled_date: str = Field(
        ...,
        description="Scheduled delivery date in ISO 8601 format.",
        examples=["2025-01-20T10:00:00+00:00"],
    )

    status: DeliveryStatus = Field(
        ...,
        description="Current delivery status.",
        examples=["scheduled", "in_transit"],
    )

    carrier: str = Field(
        ...,
        description="Carrier name.",
        examples=["UPS", "FedEx", "DHL"],
    )

    total_items: int = Field(
        ...,
        description="Total number of items in the delivery.",
        examples=[20],
    )


class GetDeliveryScheduleInput(BaseModel):
    """Input model for retrieving delivery schedule for a store."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )


class GetDeliveryScheduleOutput(BaseModel):
    """Output model with upcoming deliveries."""

    model_config = ConfigDict(extra="forbid")

    deliveries: List[DeliveryScheduleItem]


class GetDeliveryScheduleTool(Tool):
    """Retrieve upcoming delivery schedule for a store."""

    @property
    def name(self) -> str:
        return "sap_api_get_delivery_schedule"

    @property
    def description(self) -> str:
        return "Returns upcoming scheduled or in-transit deliveries for a store."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetDeliveryScheduleInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetDeliveryScheduleOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetDeliveryScheduleInput,
    ) -> GetDeliveryScheduleOutput:

        deliveries = db.get_all(Delivery)

        store_deliveries = [
            d for d in deliveries
            if d.store_number == request.store_number
        ]

        if not store_deliveries:
            raise Tool.ExecutionError(
                f"Store '{request.store_number}' was not found."
            )

        upcoming = [
            d for d in store_deliveries
            if d.status in (
                DeliveryStatus.SCHEDULED,
                DeliveryStatus.IN_TRANSIT,
            )
        ]

        upcoming_sorted = sorted(
            upcoming,
            key=lambda d: d.scheduled_date
        )

        return GetDeliveryScheduleOutput(
            deliveries=[
                DeliveryScheduleItem(
                    po_number=d.po_number,
                    scheduled_date=d.scheduled_date.isoformat(),
                    status=d.status,
                    carrier=d.carrier or "Unknown",
                    total_items=d.total_items,
                )
                for d in upcoming_sorted
            ]
        )
