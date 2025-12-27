from typing import Type, Optional, List, Dict
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import TimeEntry


class TimeEntryDateRange(BaseModel):
    """Date range filter for time entries."""

    start: str = Field(
        ...,
        description="Start date (ISO-8601).",
        examples=["2025-11-01"]
    )
    end: str = Field(
        ...,
        description="End date (ISO-8601).",
        examples=["2025-11-30"]
    )


class WorkdayTimeEntriesQueryInput(BaseModel):
    """Input model for workday_time_entries_query."""

    employee_id: Optional[str] = Field(
        None,
        description="Filter by employee ID.",
        examples=["EMP-00123"]
    )
    project_code: Optional[str] = Field(
        None,
        description="Filter by project code.",
        examples=["PRJ-2025-001"]
    )
    date_range: Optional[Dict[str, str]] = Field(
        None,
        description="Filter by date range (start, end).",
        examples=[{"start": "2025-11-01", "end": "2025-11-30"}]
    )
    limit: Optional[int] = Field(
        None,
        description="Maximum number of results to return.",
        examples=[100]
    )


class WorkdayTimeEntriesQueryOutput(BaseModel):
    """Output model for workday_time_entries_query."""

    model_config = ConfigDict(extra="forbid")

    entries: List[TimeEntry] = Field(
        ...,
        description="List of matching time entries."
    )


class WorkdayTimeEntriesQueryTool(Tool):
    """Query time entries with filters."""

    @property
    def name(self) -> str:
        return "time_entries_query"

    @property
    def summary(self) -> str:
        return "Query time entries with filters."

    @property
    def description(self) -> str:
        return (
            "Returns list of time entries matching specified filters. "
            "Use to pull time entries for billing, project analysis, or sustainability reporting."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayTimeEntriesQueryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayTimeEntriesQueryOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayTimeEntriesQueryInput
    ) -> WorkdayTimeEntriesQueryOutput:
        """Filter time entries based on provided criteria."""

        entries = db.get_all(TimeEntry)

        if request.employee_id:
            entries = [
                e for e in entries
                if e.employee_id == request.employee_id
            ]

        if request.project_code:
            entries = [
                e for e in entries
                if e.project_code == request.project_code
            ]

        if request.date_range:
            dr = request.date_range
            if "start" not in dr or "end" not in dr:
                raise Tool.ExecutionError("date_range must include both 'start' and 'end'.")

            start = dr["start"]
            end = dr["end"]

            entries = [
                e for e in entries
                if start <= e.date <= end
            ]

        if request.limit is not None:
            entries = entries[: request.limit]

        return WorkdayTimeEntriesQueryOutput(entries=entries)
