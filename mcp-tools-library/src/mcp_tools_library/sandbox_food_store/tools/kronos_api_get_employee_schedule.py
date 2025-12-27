from datetime import datetime
from typing import List, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import ShiftSchedule


class GetEmployeeScheduleInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    employee_id: str = Field(
        ...,
        description="Employee identifier.",
        examples=["EMP-00012345"],
    )
    start_date: datetime = Field(
        ...,
        description="Start date (inclusive).",
        examples=["2025-12-01"],
    )
    end_date: datetime = Field(
        ...,
        description="End date (inclusive).",
        examples=["2025-12-07"],
    )


class GetEmployeeScheduleOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    shifts: List[ShiftSchedule] = Field(
        ...,
        description="List of scheduled shifts."
    )


class GetEmployeeScheduleTool(Tool):

    @property
    def name(self) -> str:
        return "kronos_api_get_employee_schedule"

    @property
    def description(self) -> str:
        return "Retrieves the scheduled shifts for a specific employee over a given date range." \
        "Returns shift details including date, start time, end time, and assigned position."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetEmployeeScheduleInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetEmployeeScheduleOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetEmployeeScheduleInput,
    ) -> GetEmployeeScheduleOutput:

        if request.start_date > request.end_date:
            raise Tool.ExecutionError("Invalid date range.")

        schedules = db.get_all(ShiftSchedule)

        employee_schedules = [
            s for s in schedules
            if s.employee_id == request.employee_id
            and request.start_date <= s.shift_date <= request.end_date
            and s.is_scheduled
        ]

        if not employee_schedules:
            raise Tool.ExecutionError(
                f"Employee '{request.employee_id}' not found or has no scheduled shifts."
            )

        employee_schedules.sort(key=lambda s: s.shift_date)

        return GetEmployeeScheduleOutput(shifts=employee_schedules)
