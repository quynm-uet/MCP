from typing import List, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import TimeCorrection, TimeCorrectionStatus


class GetPendingCorrectionsInput(BaseModel):
    """Input model for retrieving pending time corrections for a store."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )


class GetPendingCorrectionsOutput(BaseModel):
    """Output model containing pending time corrections."""

    model_config = ConfigDict(extra="forbid")

    corrections: List[TimeCorrection] = Field(
        ...,
        description="Pending time correction requests for the store.",
    )


class GetPendingCorrectionsTool(Tool):
    """Retrieve pending time correction requests for a store."""

    @property
    def name(self) -> str:
        return "kronos_api_get_pending_corrections"

    @property
    def description(self) -> str:
        return (
            "Retrieves all pending time correction requests for a store. "
            "Used by managers to review and approve corrections."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetPendingCorrectionsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetPendingCorrectionsOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetPendingCorrectionsInput,
    ) -> GetPendingCorrectionsOutput:

        corrections = db.get_all(TimeCorrection)

        store_corrections = [
            c for c in corrections
            if c.store_number == request.store_number
        ]

        if not store_corrections:
            raise Tool.ExecutionError(
                f"Store '{request.store_number}' was not found."
            )

        pending = [
            c for c in store_corrections
            if c.status == TimeCorrectionStatus.PENDING
        ]

        return GetPendingCorrectionsOutput(
            corrections=pending
        )
