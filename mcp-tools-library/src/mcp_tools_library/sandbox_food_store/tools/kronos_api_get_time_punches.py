from datetime import datetime
from typing import List, Type, Optional

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import TimePunch


def normalize_hhmm(value: Optional[str]) -> Optional[str]:
    """
    Normalize time string to HH:MM format.

    Examples:
    - "08:00:00" -> "08:00"
    - "08:00"    -> "08:00"
    - None       -> None
    """
    if value is None:
        return None

    return value[:5]


class GetTimePunchesInput(BaseModel):
    """Input model for retrieving time punches."""

    model_config = ConfigDict(extra="forbid")

    employee_id: str = Field(
        ...,
        description="Employee ID.",
        examples=["EMP-00012345"],
    )
    date: datetime = Field(
        ...,
        description="Date to retrieve punches for.",
        examples=["2025-12-05"],
    )


class GetTimePunchesOutput(BaseModel):
    """Output model containing time punches."""

    model_config = ConfigDict(extra="forbid")

    punches: List[TimePunch] = Field(
        ...,
        description="List of time punch records for the date.",
    )


class GetTimePunchesTool(Tool):
    """Retrieve actual time punches for an employee on a given date."""

    @property
    def name(self) -> str:
        return "kronos_api_get_time_punches"

    @property
    def description(self) -> str:
        return (
            "Retrieves the actual clock-in and clock-out times for an employee on a given date. "
            "Returns punch records including punch_in, punch_out, and calculated hours_worked.	"
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetTimePunchesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetTimePunchesOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetTimePunchesInput,
    ) -> GetTimePunchesOutput:

        punches = db.get_all(TimePunch)

        day = request.date.date()

        matched = [
            p for p in punches
            if p.employee_id == request.employee_id
            and p.punch_date.date() == day
        ]

        if not matched:
            raise Tool.ExecutionError(
                f"No time punches found for employee "
                f"'{request.employee_id}' on {day}."
            )

        normalized = [
            TimePunch(
                id=p.id,
                employee_id=p.employee_id,
                store_number=p.store_number,
                punch_date=p.punch_date,
                punch_in=normalize_hhmm(p.punch_in),
                punch_out=normalize_hhmm(p.punch_out),
                hours_worked=p.hours_worked,
            )
            for p in matched
        ]

        return GetTimePunchesOutput(punches=normalized)
