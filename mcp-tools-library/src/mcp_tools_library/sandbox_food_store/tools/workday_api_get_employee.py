from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict, model_validator

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee


class GetEmployeeInput(BaseModel):

    employee_id: Optional[str] = Field(
        None, description="Employee identifier", examples=["EMP-00012345"]
    )
    email: Optional[str] = Field(
        None, description="Employee email address", examples=["john.smith@company.com"]
    )

    @model_validator(mode="after")
    def check_at_least_one_parameter(self):
        """Validate that at least one of employee_id or email is provided."""
        if not self.employee_id and not self.email:
            raise ValueError("Must provide either employee_id or email")
        return self


class GetEmployeeOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    employee_data: dict = Field(
        ..., description="Employee record from employees table including employee_id, email, first_name, last_name, role, store_number, hire_date, manager_employee_id, district_manager_employee_id, employment_status."
    )


class GetEmployeeTool(Tool):
    """Tool for retrieving employee profile information."""

    @property
    def name(self) -> str:
        return "workday_api_get_employee"

    @property
    def description(self) -> str:
        return (
            "Retrieves complete employee profile including role, store assignment, hire date, manager, and employment status."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetEmployeeInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetEmployeeOutput

    async def run(self, db: InMemoryDatabase, request: GetEmployeeInput) -> GetEmployeeOutput:
        """Retrieve employee profile by employee_id or email."""
        employee = None

        if request.employee_id:
            employee = db.get_by_id(Employee, request.employee_id)

        if not employee and request.email:
            all_employees = db.get_all(Employee)
            for emp in all_employees:
                if emp.email == request.email:
                    employee = emp
                    break

        if employee is None:
            if request.employee_id and request.email:
                raise Tool.ExecutionError(
                    f"Employee not found: employee_id='{request.employee_id}' or email='{request.email}'"
                )
            elif request.employee_id:
                raise Tool.ExecutionError(
                    f"Employee not found: employee_id='{request.employee_id}'"
                )
            else:
                raise Tool.ExecutionError(
                    f"Employee not found: email='{request.email}'"
                )

        return GetEmployeeOutput(employee_data=employee.model_dump(mode='json'))
