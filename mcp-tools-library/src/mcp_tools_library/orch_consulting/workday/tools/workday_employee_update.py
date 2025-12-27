from __future__ import annotations

from typing import Optional, Type

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Employee


class WorkdayEmployeeEditableFields(BaseModel):
    """
    Editable subset of Employee fields.
    All fields are optional; None means "clear field".
    """

    model_config = ConfigDict(extra="forbid")

    job_title: Optional[str] = Field(
        None,
        description="Job title of the employee.",
        examples=["Consultant"],
    )

    department_id: Optional[str] = Field(
        None,
        description="Department identifier.",
        examples=["DEPT-001"],
    )

    office: Optional[str] = Field(
        None,
        description="Office location.",
        examples=["New York"],
    )

    hire_date: Optional[str] = Field(
        None,
        description="Employment start date (YYYY-MM-DD).",
        examples=["2022-04-15"],
    )

    last_working_day: Optional[str] = Field(
        None,
        description="Last working day for the employee (YYYY-MM-DD).",
        examples=["2024-01-10"],
    )

    address: Optional[str] = Field(
        None,
        description="Street address.",
        examples=["5th Avenue"],
    )

    city: Optional[str] = Field(
        None,
        description="City of residence.",
        examples=["New York"],
    )

    state: Optional[str] = Field(
        None,
        description="State of residence.",
        examples=["NY"],
    )

    postal_code: Optional[str] = Field(
        None,
        description="Postal code.",
        examples=["10001"],
    )

    pto_balance_days: Optional[float] = Field(
        None,
        description="Available PTO balance in days.",
        examples=[12.5],
    )

    pto_accrual_rate: Optional[float] = Field(
        None,
        description="PTO accrual rate (days per month).",
        examples=[1.25],
    )

    emergency_contact_name: Optional[str] = Field(
        None,
        description="Emergency contact name.",
        examples=["John Doe"],
    )

    emergency_contact_phone: Optional[str] = Field(
        None,
        description="Emergency contact phone number.",
        examples=["+1-555-0123"],
    )

    visa_type: Optional[str] = Field(
        None,
        description="Visa type for work authorization.",
        examples=["H1B"],
    )

    visa_expiration_date: Optional[str] = Field(
        None,
        description="Visa expiration date (YYYY-MM-DD).",
        examples=["2026-12-31"],
    )


class WorkdayEmployeeUpdateInput(BaseModel):
    """
    Request to update specific employee fields.
    Only explicitly defined editable fields are supported.
    Null values = ignored.
    """

    model_config = ConfigDict(extra="forbid")

    employee_id: str = Field(
        ...,
        description="Employee ID whose record will be updated.",
        examples=["EMP-00123"]
    )

    fields: WorkdayEmployeeEditableFields = Field(
        ...,
        description="Dictionary of employee fields to update. Only editable fields are allowed.",
        examples=[{
            "emergency_contact_name": "John Doe",
            "emergency_contact_phone": "+1-555-0123",
            "visa_type": "H1B",
            "visa_expiration_date": "2026-12-31"
        }]
    )


class WorkdayEmployeeUpdateOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Indicates whether the employee record was updated successfully.",
        examples=[True]
    )


class WorkdayEmployeeUpdateTool(Tool):

    @property
    def name(self) -> str:
        return "employee_update"

    @property
    def summary(self) -> str:
        return "Update employee information fields."

    @property
    def description(self) -> str:
        return (
            "Updates one or more fields in an employee record. "
            "Use to update emergency contacts, personal information, or visa details."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayEmployeeUpdateInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayEmployeeUpdateOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayEmployeeUpdateInput
    ) -> WorkdayEmployeeUpdateOutput:

        employee = db.get_by_id(Employee, request.employee_id)
        if employee is None:
            raise Tool.ExecutionError(f"Employee '{request.employee_id}' does not exist.")

        updates = request.fields.model_dump()

        provided_fields = {
            key: value 
            for key, value in updates.items()
            if key in request.fields.model_fields_set
        }

        if not provided_fields:
            raise Tool.ExecutionError("No valid non-null fields provided for update.")

        non_null_updates = {k: v for k, v in provided_fields.items() if v is not None}

        allowed = set(Employee.model_fields.keys())
        for field in non_null_updates:
            if field not in allowed:
                raise Tool.ExecutionError(f"Employee model has no field '{field}'.")

        raw = employee.model_dump()
        raw.update(non_null_updates)

        updated = Employee.model_validate(raw)
        db.update(updated)

        return WorkdayEmployeeUpdateOutput(success=True)
