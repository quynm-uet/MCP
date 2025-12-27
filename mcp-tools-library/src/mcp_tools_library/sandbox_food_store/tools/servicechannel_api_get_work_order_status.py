from typing import Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase

from ..models import WorkOrder


class GetWorkOrderStatusInput(BaseModel):
    """Input model for retrieving work order status."""

    model_config = ConfigDict(extra="forbid")

    work_order_id: str = Field(
        ...,
        description="Unique work order identifier.",
        examples=["WO-00000001"],
    )


class GetWorkOrderStatusOutput(BaseModel):
    """Output model containing work order details."""

    model_config = ConfigDict(extra="forbid")

    work_order_data: WorkOrder = Field(
        ...,
        description=(
            "Work order record including identifiers, vendor reference, "
            "current status, priority, work type, scheduling, and cost details."
        ),
    )


class GetWorkOrderStatusTool(Tool):
    """Retrieve the current status and details of a work order."""

    @property
    def name(self) -> str:
        return "servicechannel_api_get_work_order_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves current status of a work order including scheduling information and technician assignment."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetWorkOrderStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetWorkOrderStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetWorkOrderStatusInput,
    ) -> GetWorkOrderStatusOutput:
        work_order = db.get_by_id(WorkOrder, request.work_order_id)

        if work_order is None:
            raise Tool.ExecutionError(
                f"Work order with id '{request.work_order_id}' not found"
            )

        return GetWorkOrderStatusOutput(work_order_data=work_order)
