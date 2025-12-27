from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee


class WorkdayEmployeeGetInput(BaseModel):
    """Input model for workday_employee_get."""

    employee_id: str = Field(
        ...,
        description="Employee ID or email address.",
        examples=["EMP-00123", "jane.doe@northbridge.com"]
    )


class WorkdayEmployeeGetOutput(BaseModel):
    """Output model for workday_employee_get."""

    model_config = ConfigDict(extra="forbid")

    employee: Employee = Field(
        ...,
        description="Employee record."
    )


class WorkdayEmployeeGetTool(Tool):
    """Retrieve employee information by employee ID."""

    @property
    def name(self) -> str:
        return "employee_get"

    @property
    def summary(self) -> str:
        return "Retrieve employee information by employee ID."

    @property
    def description(self) -> str:
        return (
            "Returns an employee record including basic info, job title, department, and "
            "employment status. Use to verify identity, get manager info, or check employment status."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayEmployeeGetInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayEmployeeGetOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayEmployeeGetInput
    ) -> WorkdayEmployeeGetOutput:
        """Look up an employee by employee_id or email."""

        all_employees = db.get_all(Employee)

        match = None
        identifier = request.employee_id.strip().lower()

        for emp in all_employees:
            if emp.employee_id.lower() == identifier or emp.email.lower() == identifier:
                match = emp
                break

        if match is None:
            raise Tool.ExecutionError(
                f"Employee '{request.employee_id}' not found"
            )

        return WorkdayEmployeeGetOutput(employee=match)
