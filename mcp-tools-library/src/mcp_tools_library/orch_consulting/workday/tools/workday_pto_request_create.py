"""Create a new PTO or leave request in Workday."""

from typing import Type
from datetime import date
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PtoRequest, LeaveType, PTOStatus, Employee


class WorkdayPTORequestCreateInput(BaseModel):
    employee_id: str = Field(
        ...,
        description="Employee ID submitting the request.",
        examples=["EMP-00123"]
    )
    leave_type: LeaveType = Field(
        ...,
        description="Type of leave requested (must match LeaveType enum).",
        examples=["PTO", "Sick", "Parental", "Medical", "Sabbatical"]
    )
    start_date: str = Field(
        ...,
        description="Start date of leave (ISO-8601).",
        examples=["2025-12-20"]
    )
    end_date: str = Field(
        ...,
        description="End date of leave (ISO-8601).",
        examples=["2025-12-27"]
    )
    hours: float = Field(
        ...,
        description="Total number of hours requested.",
        examples=[40.0]
    )


class WorkdayPTORequestCreateOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(
        ...,
        description="Unique identifier for created PTO request."
    )


class WorkdayPTORequestCreateTool(Tool):

    @property
    def name(self) -> str:
        return "pto_request_create"

    @property
    def summary(self) -> str:
        return "Submit a PTO or leave request."

    @property
    def description(self) -> str:
        return (
            "Creates a new PTO/leave request for an employee. "
            "Supports PTO, Sick, Parental, Medical, and Sabbatical leave types."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayPTORequestCreateInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayPTORequestCreateOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayPTORequestCreateInput
    ) -> WorkdayPTORequestCreateOutput:

        employees = db.get_all(Employee)
        emp = next((e for e in employees if e.employee_id == request.employee_id), None)

        if emp is None:
            raise Tool.ExecutionError(f"Employee '{request.employee_id}' not found")

        try:
            leave_type_enum = LeaveType(request.leave_type)
        except ValueError:
            raise Tool.ExecutionError(
                f"Invalid leave_type '{request.leave_type}'. "
                f"Must be one of: {[e.value for e in LeaveType]}"
            )

        try:
            start = date.fromisoformat(request.start_date)
            end = date.fromisoformat(request.end_date)
        except ValueError:
            raise Tool.ExecutionError("Dates must be in ISO-8601 format YYYY-MM-DD.")

        if end < start:
            raise Tool.ExecutionError("End date cannot be earlier than start date")

        if request.hours <= 0:
            raise Tool.ExecutionError("Hours must be positive")

        year_str = str(start.year)
        existing = db.get_all(PtoRequest)
        seq = sum(1 for r in existing if r.pto_request_id.startswith(f"PTO-{year_str}-")) + 1
        request_id = f"PTO-{year_str}-{seq:05d}"

        new_record = PtoRequest(
            pto_request_id=request_id,
            employee_id=request.employee_id,
            leave_type=leave_type_enum,
            pto_start_date=request.start_date,
            pto_end_date=request.end_date,
            pto_status=PTOStatus.PENDING,
            hours=request.hours,
            approver_employee_id=None,
            approved_date=None,
            created_at=start.isoformat()
        )

        db.create(new_record)

        return WorkdayPTORequestCreateOutput(request_id=request_id)