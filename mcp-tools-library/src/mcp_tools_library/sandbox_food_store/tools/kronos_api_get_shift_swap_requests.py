from typing import List, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import ShiftSwapRequest, ShiftSwapStatus


class GetShiftSwapRequestsInput(BaseModel):
    """Input model for retrieving shift swap requests."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )


class GetShiftSwapRequestsOutput(BaseModel):
    """Output model containing shift swap requests."""

    model_config = ConfigDict(extra="forbid")

    swap_requests: List[ShiftSwapRequest] = Field(
        ...,
        description="List of shift swap requests for the store.",
    )


class GetShiftSwapRequestsTool(Tool):
    """Retrieve shift swap requests for a store."""

    @property
    def name(self) -> str:
        return "kronos_api_get_shift_swap_requests"

    @property
    def description(self) -> str:
        return "Retrieves all pending shift swap requests for a store, showing both employees involved in the proposed swap."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetShiftSwapRequestsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetShiftSwapRequestsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetShiftSwapRequestsInput,
    ) -> GetShiftSwapRequestsOutput:

        swaps = db.get_all(ShiftSwapRequest)

        result = [
            s for s in swaps
            if (
                s.status == ShiftSwapStatus.PENDING
                and (
                    s.requesting_store == request.store_number
                    or s.target_store == request.store_number
                )
            )
        ]

        if not result:
            raise Tool.ExecutionError(
                f"No shift swap requests found for store '{request.store_number}'."
            )

        return GetShiftSwapRequestsOutput(
            swap_requests=result
        )
