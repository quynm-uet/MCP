from typing import Type, Optional, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PtoRequest, PTOStatus


class PTORequestDateRange(BaseModel):
    """Date range filter for PTO requests."""
    
    start: str = Field(
        ...,
        description="Start of date range (ISO-8601).",
        examples=["2025-12-01"]
    )
    end: str = Field(
        ...,
        description="End of date range (ISO-8601).",
        examples=["2025-12-31"]
    )


class PTORequestFilter(BaseModel):
    status: Optional[str] = Field(
        None,
        description="PTO status to filter by. Allowed values: Pending, Approved, Rejected, Cancelled.",
        examples=["Pending"]
    )
    employee_id: Optional[str] = Field(
        None,
        description="Employee ID to filter by.",
        examples=["EMP-00123"]
    )
    date_range: Optional[PTORequestDateRange] = Field(
        None,
        description="Filter PTO requests by start/end date range.",
        examples=[
            {
                "start": "2025-12-01",
                "end": "2025-12-31"
            }
        ]
    )


class WorkdayPTORequestsQueryInput(BaseModel):
    filter: Optional[PTORequestFilter] = Field(
        None,
        description="Optional filter criteria: status, employee_id, or date_range.",
        examples=[
            {
                "status": "Pending",
                "employee_id": "EMP-00123",
                "date_range": {"start": "2025-12-01", "end": "2025-12-31"}
            }
        ]
    )
    limit: Optional[int] = Field(
        None,
        description="Maximum number of PTO requests to return.",
        examples=[50]
    )


class WorkdayPTORequestsQueryOutput(BaseModel):
    """Output model for workday_pto_requests_query."""

    model_config = ConfigDict(extra="forbid")

    requests: List[PtoRequest] = Field(
        ...,
        description="List of matching PTO requests."
    )


class WorkdayPTORequestsQueryTool(Tool):
    """Query PTO requests using filters."""

    @property
    def name(self) -> str:
        return "pto_requests_query"

    @property
    def summary(self) -> str:
        return "Query PTO requests with filters."

    @property
    def description(self) -> str:
        return (
            "Return a list of PTO requests filtered by optional criteria such as "
            "status, employee_id, or date_range. Useful for managers reviewing pending "
            "requests or to check overlapping PTO periods."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayPTORequestsQueryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayPTORequestsQueryOutput

    async def run(
            self,
            db: InMemoryDatabase,
            request: WorkdayPTORequestsQueryInput
        ) -> WorkdayPTORequestsQueryOutput:

            all_reqs = db.get_all(PtoRequest)
            flt = request.filter

            if flt is None:
                limited = all_reqs[: request.limit] if request.limit else all_reqs
                return WorkdayPTORequestsQueryOutput(requests=limited)

            result = all_reqs

            if flt.status is not None:
                try:
                    status_enum = PTOStatus(flt.status)
                except ValueError:
                    raise Tool.ExecutionError(
                        f"Invalid PTO status '{flt.status}'. Allowed: {[v.value for v in PTOStatus]}"
                    )
                result = [r for r in result if r.pto_status == status_enum]

            if flt.employee_id is not None:
                result = [r for r in result if r.employee_id == flt.employee_id]

            if flt.date_range is not None:
                start = flt.date_range.start
                end = flt.date_range.end
                result = [
                    r
                    for r in result
                    if r.pto_start_date >= start and r.pto_end_date <= end
                ]

            if request.limit is not None:
                result = result[: request.limit]

            return WorkdayPTORequestsQueryOutput(requests=result)
