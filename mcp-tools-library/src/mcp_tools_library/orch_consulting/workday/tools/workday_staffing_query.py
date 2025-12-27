from typing import Type, Optional, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import StaffingAssignment


class DateRange(BaseModel):
    """Date range filter (not used for filtering because DB is non-historical)."""

    start: str = Field(..., description="Start date (ISO).")
    end: str = Field(..., description="End date (ISO).")


class WorkdayStaffingQueryInput(BaseModel):
    """Input model for workday_staffing_query."""

    project_code: Optional[str] = Field(
        None,
        description="Filter by project code.",
        examples=["PRJ-2025-001"]
    )

    employee_id: Optional[str] = Field(
        None,
        description="Filter by employee ID.",
        examples=["EMP-00123"]
    )

    staffing_status: Optional[str] = Field(
        None,
        description="Filter by staffing status: Active, Completed, Between Projects.",
        examples=["Active"]
    )

    job_title: Optional[str] = Field(
        None,
        description="Filter by job title: Analyst, Consultant, Manager, Partner.",
        examples=["Consultant"]
    )

    date_range: Optional[DateRange] = Field(
        None,
        description="Date range filter (accepted but not used because DB has no historical records).",
        examples=[{
            "start": "2025-11-01",
            "end": "2025-11-30"
        }]
    )

    limit: Optional[int] = Field(
        None,
        description="Maximum number of results to return.",
        examples=[100]
    )


class WorkdayStaffingQueryOutput(BaseModel):
    """Output model for workday_staffing_query."""

    model_config = ConfigDict(extra="forbid")

    staffing_records: List[StaffingAssignment] = Field(
        ...,
        description="List of staffing assignments matching filters."
    )


class WorkdayStaffingQueryTool(Tool):
    """Query staffing assignments with multiple filters."""

    @property
    def name(self) -> str:
        return "staffing_query"

    @property
    def summary(self) -> str:
        return "Query project staffing records with filters."

    @property
    def description(self) -> str:
        return (
            "Returns list of staffing assignments matching filters. "
            "Use to get all employees on a project, identify team composition, perform bulk operations, or check client conflicts requiring access removal."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayStaffingQueryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayStaffingQueryOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayStaffingQueryInput
    ) -> WorkdayStaffingQueryOutput:
        """Filter staffing assignments manually using DB.get_all()."""

        all_staffing = db.get_all(StaffingAssignment)
        results = []

        for s in all_staffing:
            if request.project_code is not None and s.project_code != request.project_code:
                continue

            if request.employee_id is not None and s.employee_id != request.employee_id:
                continue

            if request.staffing_status is not None and s.staffing_status.value != request.staffing_status:
                continue

            if request.job_title is not None and s.job_title.value != request.job_title:
                continue

            results.append(s)

            if request.limit is not None and len(results) >= request.limit:
                break

        return WorkdayStaffingQueryOutput(staffing_records=results)
