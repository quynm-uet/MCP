from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import (
    WorkOrder,
    WorkOrderPriority,
    WorkOrderStatus,
)


class EscalateWorkOrderInput(BaseModel):
    """Input model for escalating a work order."""

    model_config = ConfigDict(extra="forbid")

    work_order_id: str = Field(
        ...,
        description="Work order ID to escalate.",
        examples=["WO-00000001"],
    )
    escalation_reason: str = Field(
        ...,
        description="Reason for escalation.",
        examples=["SLA breach imminent"],
    )


class EscalateWorkOrderOutput(BaseModel):
    """Output model for work order escalation."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Whether escalation was successful.",
        examples=[True],
    )
    new_priority: WorkOrderPriority = Field(
        ...,
        description="Updated priority after escalation.",
        examples=[WorkOrderPriority.EMERGENCY],
    )


class EscalateWorkOrderTool(Tool):
    """Escalates an existing work order."""

    @property
    def name(self) -> str:
        return "servicechannel_api_escalate_work_order"

    @property
    def description(self) -> str:
        return (
            "Escalates a work order to vendor management for priority handling, typically when SLA is at risk or store impact is critical."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return EscalateWorkOrderInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return EscalateWorkOrderOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: EscalateWorkOrderInput,
    ) -> EscalateWorkOrderOutput:
        work_order = db.get_by_id(WorkOrder, request.work_order_id)
        if work_order is None:
            raise Tool.ExecutionError(
                f"Work order {request.work_order_id} not found"
            )

        if work_order.status in {
            WorkOrderStatus.COMPLETED,
            WorkOrderStatus.CANCELLED,
        }:
            raise Tool.ExecutionError(
                "Cannot escalate a completed or cancelled work order"
            )

        work_order.priority = WorkOrderPriority.EMERGENCY
        db.update(work_order)

        return EscalateWorkOrderOutput(
            success=True,
            new_priority=work_order.priority,
        )
