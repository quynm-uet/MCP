from datetime import datetime, timezone
from typing import Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import TimeCorrection, TimeCorrectionStatus


FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)

class ApproveTimeCorrectionInput(BaseModel):
    """Input model for approving a time correction."""

    model_config = ConfigDict(extra="forbid")

    correction_id: str = Field(
        ...,
        description="Time correction ID.",
        examples=["COR-00001234"],
    )
    approver_id: str = Field(
        ...,
        description="Employee ID of approver.",
        examples=["EMP-00099999"],
    )


class ApproveTimeCorrectionOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="True if correction was approved successfully."
    )
    status: TimeCorrectionStatus = Field(
        ...,
        description="Updated correction status.",
        examples=["approved"],
    )


class ApproveTimeCorrectionTool(Tool):
    """Approve a pending time correction request."""

    @property
    def name(self) -> str:
        return "kronos_api_approve_time_correction"

    @property
    def description(self) -> str:
        return "Approves a time punch correction, updating its status and recording the approving manager. " \
        "Once approved, the timecard is updated with the corrected time."

    @property
    def request_model(self) -> Type[BaseModel]:
        return ApproveTimeCorrectionInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ApproveTimeCorrectionOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: ApproveTimeCorrectionInput,
    ) -> ApproveTimeCorrectionOutput:

        correction = db.get_by_id(TimeCorrection, request.correction_id)
        if correction is None:
            raise Tool.ExecutionError(
                f"Time correction '{request.correction_id}' not found."
            )

        if correction.status != TimeCorrectionStatus.PENDING:
            raise Tool.ExecutionError(
                f"Time correction '{request.correction_id}' is not in pending status."
            )

        updated = correction.model_copy(
            update={
                "status": TimeCorrectionStatus.APPROVED,
                "approver_id": request.approver_id,
                "approved_date": FIXED_CURRENT_TIME,
            }
        )

        db.update(updated)

        return ApproveTimeCorrectionOutput(
            success=True,
            status=updated.status,
        )
