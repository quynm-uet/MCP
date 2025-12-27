from datetime import datetime, timezone
from typing import Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import TimeCorrection, TimeCorrectionType, TimeCorrectionStatus


class SubmitTimeCorrectionInput(BaseModel):
    """Input model for submitting a time correction request."""

    model_config = ConfigDict(extra="forbid")

    employee_id: str = Field(
        ...,
        description="Employee ID.",
        examples=["EMP-00012345"],
    )
    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )
    date: datetime = Field(
        ...,
        description="Date of the time punch to correct.",
        examples=["2025-12-05"],
    )
    correction_type: TimeCorrectionType = Field(
        ...,
        description="Type of correction.",
        examples=["missed_clock_in"],
    )
    correct_time: str = Field(
        ...,
        description="Corrected time in HH:MM format.",
        examples=["08:00"],
    )
    original_time: str | None = Field(
        None,
        description="Original incorrect time (if applicable).",
        examples=["08:30"],
    )
    reason: str = Field(
        ...,
        description="Reason for time correction.",
        examples=["Employee forgot to clock in due to rush"],
    )


class SubmitTimeCorrectionOutput(BaseModel):
    """Output model for time correction submission."""

    model_config = ConfigDict(extra="forbid")

    correction_id: str = Field(
        ...,
        description="Generated correction ID.",
        examples=["COR-00001234"],
    )
    status: TimeCorrectionStatus = Field(
        ...,
        description="Correction status.",
        examples=["pending"],
    )


class SubmitTimeCorrectionTool(Tool):
    """Submit a time punch correction request."""

    @property
    def name(self) -> str:
        return "kronos_api_submit_time_correction"

    @property
    def description(self) -> str:
        return (
            "Creates a time correction request for a missed or incorrect time punch. "
            "The correction enters pending status and requires manager approval before updating the timecard."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return SubmitTimeCorrectionInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return SubmitTimeCorrectionOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: SubmitTimeCorrectionInput,
    ) -> SubmitTimeCorrectionOutput:

        existing = db.get_all(TimeCorrection)
        next_index = len(existing) + 1
        correction_id = f"COR-{next_index:08d}"

        correction = TimeCorrection(
            id=correction_id,
            employee_id=request.employee_id,
            store_number=request.store_number,
            correction_date=request.date,
            correction_type=request.correction_type,
            original_time=request.original_time,
            correct_time=request.correct_time,
            reason=request.reason,
            status=TimeCorrectionStatus.PENDING,
            approver_id=None,
            approved_date=None,
        )

        db.create(correction)

        return SubmitTimeCorrectionOutput(
            correction_id=correction_id,
            status=TimeCorrectionStatus.PENDING,
        )
