from datetime import datetime, timedelta, timezone
from typing import List, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Delivery, DeliveryIssueType, DeliveryStatus, InventoryLevel

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class EmergencyOrderItem(BaseModel):
    """Single item for emergency order."""

    model_config = ConfigDict(extra="forbid")

    sku: str = Field(
        ...,
        description="Product SKU."
    )
    quantity: int = Field(
        ...,
        ge=1,
        description="Quantity to order."
    )


class CreateEmergencyOrderInput(BaseModel):
    """Input model for creating an emergency purchase order."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )

    items: List[EmergencyOrderItem] = Field(
        ...,
        description="List of items to include in the emergency order.",
        examples=[
            [
                {
                    "sku": "SKU-ESPRESSO-BEANS-5LB",
                    "quantity": 10,
                },
                {
                    "sku": "SKU-MILK-2L",
                    "quantity": 5,
                },
            ]
        ],
    )

    priority: str = Field(
        ...,
        description="Order priority level.",
        examples=[
            "critical",
            "high",
        ],
    )


class CreateEmergencyOrderOutput(BaseModel):
    """Output model for emergency order creation."""

    model_config = ConfigDict(extra="forbid")

    po_number: str = Field(
        ...,
        description="Generated purchase order number."
    )
    scheduled_delivery: datetime = Field(
        ...,
        description="Expected delivery datetime."
    )


class CreateEmergencyOrderTool(Tool):
    """Create an emergency purchase order for critical inventory items."""

    @property
    def name(self) -> str:
        return "sap_api_create_emergency_order"

    @property
    def description(self) -> str:
        return (
            "Creates an expedited purchase order for critical inventory items "
            "with priority processing and faster delivery."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateEmergencyOrderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateEmergencyOrderOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CreateEmergencyOrderInput
    ) -> CreateEmergencyOrderOutput:

        inventory = db.get_all(InventoryLevel)
        if not any(item.store_number == request.store_number for item in inventory):
            raise Tool.ExecutionError(
                f"Store '{request.store_number}' was not found."
            )

        existing_deliveries = db.get_all(Delivery)
        existing_po_numbers = {d.po_number for d in existing_deliveries}
        existing_delivery_ids = {d.id for d in existing_deliveries}

        # Generate unique PO number
        po_counter = 0
        while True:
            po_number = f"PO-{po_counter:08d}"
            if po_number not in existing_po_numbers:
                break
            po_counter += 1

        # Generate unique delivery ID
        delivery_counter = 0
        while True:
            delivery_id = f"DLV-{delivery_counter:08d}"
            if delivery_id not in existing_delivery_ids:
                break
            delivery_counter += 1

        total_items = sum(item.quantity for item in request.items)

        scheduled_date = FIXED_CURRENT_TIME + timedelta(days=1)

        new_delivery = Delivery(
            id=delivery_id,
            po_number=po_number,
            store_number=request.store_number,
            status=DeliveryStatus.SCHEDULED,
            scheduled_date=scheduled_date,
            actual_delivery_date=None,
            carrier="Emergency Logistics",
            tracking_number=None,
            total_items=total_items,
            items_received=None,
            issue_type=DeliveryIssueType.NONE,
            credit_requested=False,
            credit_amount=None,
        )

        db.create(new_delivery)

        return CreateEmergencyOrderOutput(
            po_number=po_number,
            scheduled_delivery=scheduled_date,
        )
