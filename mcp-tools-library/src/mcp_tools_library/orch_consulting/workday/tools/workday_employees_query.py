"""Query employee records with filters."""

from typing import Type, Optional, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import Employee, EmploymentStatus


class WorkdayEmployeesQueryInput(BaseModel):
    """Input model for workday_employees_query."""

    job_title: Optional[str] = Field(
        None,
        description="Filter by job title: Analyst, Consultant, Manager, Partner.",
        examples=["Consultant"]
    )

    department_id: Optional[str] = Field(
        None,
        description="Filter by department ID.",
        examples=["DEPT-001"]
    )

    office_location: Optional[str] = Field(
        None,
        description="Filter by office location.",
        examples=["New York"]
    )

    status: Optional[str] = Field(
        None,
        description="Filter by employment status: Active, Terminated, On Leave.",
        examples=["Active"]
    )

    employment_type: Optional[str] = Field(
        None,
        description="Filter by employment type (if used).",
        examples=["Full-Time"]
    )

    limit: Optional[int] = Field(
        None,
        description="Max number of results to return.",
        examples=[100]
    )


class WorkdayEmployeesQueryOutput(BaseModel):
    """Output model for workday_employees_query."""

    model_config = ConfigDict(extra="forbid")

    employees: List[Employee] = Field(
        ...,
        description="List of employees matching filters."
    )


class WorkdayEmployeesQueryTool(Tool):
    """Query employee records with multiple filters."""

    @property
    def name(self) -> str:
        return "employees_query"

    @property
    def summary(self) -> str:
        return "Query employee records with optional filters."

    @property
    def description(self) -> str:
        return (
            "Returns list of employee records matching filters. "
            "Use for bulk operations like granting access to all consultants, sending announcements to specific roles, or analyzing workforce composition."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayEmployeesQueryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayEmployeesQueryOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayEmployeesQueryInput
    ) -> WorkdayEmployeesQueryOutput:
        """Filter employees using only db.get_all()."""

        all_employees = db.get_all(Employee)
        results: List[Employee] = []

        for e in all_employees:

            if request.job_title is not None and e.job_title != request.job_title:
                continue

            if request.department_id is not None and e.department_id != request.department_id:
                continue

            if request.office_location is not None and e.office != request.office_location:
                continue


            if request.status is not None and e.employment_status.value != request.status:
                continue

            if request.employment_type is not None:
                if not hasattr(e, "employment_type"):
                    continue
                if getattr(e, "employment_type") != request.employment_type:
                    continue

            results.append(e)

            if request.limit is not None and len(results) >= request.limit:
                break

        return WorkdayEmployeesQueryOutput(employees=results)
