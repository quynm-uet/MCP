from typing import Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Employee


class EmployeeLookupInput(BaseModel):
    """Input model for employee lookup."""

    model_config = ConfigDict(extra="forbid")

    employee_id: Optional[str] = Field(
        None,
        description="Employee ID.",
        examples=["EMP-00012345"],
    )
    email: Optional[str] = Field(
        None,
        description="Employee email.",
        examples=["john.smith@company.com"],
    )


class EmployeeLookupOutput(BaseModel):
    """Output model for employee lookup."""

    model_config = ConfigDict(extra="forbid")

    employee_data: Employee = Field(
        ...,
        description="Employee record.",
    )


class EmployeeLookupTool(Tool):
    """Look up employee by ID or email."""

    @property
    def name(self) -> str:
        return "employee_lookup"

    @property
    def description(self) -> str:
        return (
            "Retrieves employee details including role, store assignment, manager, and certifications."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return EmployeeLookupInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return EmployeeLookupOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: EmployeeLookupInput,
    ) -> EmployeeLookupOutput:

        if not request.employee_id and not request.email:
            raise Tool.ExecutionError(
                "Must provide either employee_id or email."
            )

        employees = db.get_all(Employee)

        match = None

        if request.employee_id:
            match = next(
                (e for e in employees if e.employee_id == request.employee_id),
                None,
            )
        elif request.email:
            match = next(
                (e for e in employees if e.email == request.email),
                None,
            )

        if match is None:
            raise Tool.ExecutionError("Employee not found.")

        return EmployeeLookupOutput(employee_data=match)
