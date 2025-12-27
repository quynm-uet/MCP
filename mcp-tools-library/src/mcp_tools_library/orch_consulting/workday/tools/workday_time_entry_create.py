from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import TimeEntry, Employee


class WorkdayTimeEntryCreateInput(BaseModel):
    employee_id: str = Field(
        ...,
        description="Employee ID.",
        examples=["EMP-00123"]
    )
    date: str = Field(
        ...,
        description="Work date (ISO).",
        examples=["2025-11-22"]
    )
    hours: float = Field(
        ...,
        description="Hours worked.",
        examples=[8.0]
    )
    project_code: str = Field(
        ...,
        description="Project code.",
        examples=["PRJ-2025-001"]
    )


class WorkdayTimeEntryCreateOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entry_id: str = Field(
        ...,
        description="Unique time entry ID."
    )


class WorkdayTimeEntryCreateTool(Tool):

    @property
    def name(self) -> str:
        return "time_entry_create"
    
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
        return WorkdayTimeEntryCreateInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayTimeEntryCreateOutput

    async def run(self, db: InMemoryDatabase, request: WorkdayTimeEntryCreateInput) -> WorkdayTimeEntryCreateOutput:
        employees = db.get_all(Employee)
        employee = next((e for e in employees if e.employee_id == request.employee_id), None)

        if employee is None:
            raise Tool.ExecutionError(f"Employee '{request.employee_id}' not found")

        if request.hours <= 0:
            raise Tool.ExecutionError("Hours must be positive")

        if not request.project_code or request.project_code.strip() == "":
            raise Tool.ExecutionError("Project code cannot be empty")

        existing_entries = db.get_all(TimeEntry)

        used_numbers = []
        for te in existing_entries:
            try:
                num = int(te.entry_id.replace("TE-", ""))
                used_numbers.append(num)
            except Exception:
                pass

        next_num = (max(used_numbers) + 1) if used_numbers else 1
        entry_id = f"TE-{next_num:05d}"

        if any(te.entry_id == entry_id for te in existing_entries):
            raise Tool.ExecutionError(f"Generated time entry ID '{entry_id}' already exists — ID generation conflict.")

        new_entry = TimeEntry(
            entry_id=entry_id,
            employee_id=request.employee_id,
            date=request.date,
            hours=request.hours,
            project_code=request.project_code,
        )

        db.create(new_entry)

        return WorkdayTimeEntryCreateOutput(entry_id=entry_id)
