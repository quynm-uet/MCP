from typing import Type, Optional
from datetime import datetime, timezone

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import (
    WorkOrder,
    WorkOrderPriority,
    WorkOrderStatus,
    WorkOrderType,
    Vendor,
)

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class CreateWorkOrderInput(BaseModel):
    """Input model for creating a vendor work order."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number where service is required.",
        examples=["STR-00001234"],
    )
    store_id: str = Field(
        ...,
        description="Internal store ID.",
        examples=["001Xx000003ABC1"],
    )
    vendor_id: str = Field(
        ...,
        description="Vendor ID assigned to the work order.",
        examples=["VND-00012345"],
    )
    case_id: str = Field(
        ...,
        description="Associated case ID.",
        examples=["500Xx000004ABC1"],
    )
    asset_id: Optional[str] = Field(
        None,
        description="Optional asset ID related to the issue.",
        examples=["AST-00012345"],
    )
    priority: WorkOrderPriority = Field(
        ...,
        description="Work order priority.",
        examples=[WorkOrderPriority.URGENT],
    )
    work_type: WorkOrderType = Field(
        ...,
        description="Type of work to be performed.",
        examples=[WorkOrderType.REPAIR],
    )
    description: str = Field(
        ...,
        description="Detailed description of the issue.",
        examples=["Espresso machine E3 error - grinder blockage"],
    )


class CreateWorkOrderOutput(BaseModel):
    """Output model for work order creation."""

    model_config = ConfigDict(extra="forbid")

    work_order_id: str = Field(
        ...,
        description="Generated work order ID.",
        examples=["WO-00000042"],
    )
    status: WorkOrderStatus = Field(
        ...,
        description="Initial work order status.",
        examples=[WorkOrderStatus.NEW],
    )


class CreateWorkOrderTool(Tool):
    """Creates a new vendor work order."""

    @property
    def name(self) -> str:
        return "servicechannel_api_create_work_order"

    @property
    def description(self) -> str:
        return (
            "Creates a work order for vendor service, linking it to the case and asset. "
            "The work order is dispatched to the assigned vendor."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateWorkOrderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateWorkOrderOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CreateWorkOrderInput,
    ) -> CreateWorkOrderOutput:
        vendor = db.get_by_id(Vendor, request.vendor_id)
        if vendor is None:
            raise Tool.ExecutionError(
                f"Vendor {request.vendor_id} not found"
            )

        existing = db.get_all(WorkOrder)
        counter = 0
        while True:
            work_order_id = f"WO-{counter:08d}"
            if not any(wo.id == work_order_id for wo in existing):
                break
            counter += 1

        work_order = WorkOrder(
            id=work_order_id,
            name=request.description,
            case_id=request.case_id,
            store_id=request.store_id,
            store_number=request.store_number,
            asset_id=request.asset_id,
            vendor_id=request.vendor_id,
            status=WorkOrderStatus.NEW,
            priority=request.priority,
            work_type=request.work_type,
            created_date=FIXED_CURRENT_TIME,
        )

        db.create(work_order)

        return CreateWorkOrderOutput(
            work_order_id=work_order.id,
            status=work_order.status,
        )
