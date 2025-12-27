from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool, InMemoryDatabase
from ..models import StaffingAssignment


class WorkdayStaffingGetInput(BaseModel):
    """Input model for workday_staffing_get."""

    employee_id: str = Field(
        ...,
        description="Employee ID whose staffing record is requested.",
        examples=["EMP-00123"]
    )

    as_of_date: Optional[str] = Field(
        None,
        description="Optional date to check staffing as of (ISO-8601). "
                    "Since database has no date history, this field is accepted but not used.",
        examples=["2025-11-23"]
    )


class WorkdayStaffingGetOutput(BaseModel):
    """Output model for workday_staffing_get."""

    model_config = ConfigDict(extra="forbid")

    staffing: StaffingAssignment = Field(
        ...,
        description="Current staffing assignment for the employee, "
                    "including supervisor and Partner override authority."
    )


class WorkdayStaffingGetTool(Tool):
    """Get project staffing assignment for an employee."""

    @property
    def name(self) -> str:
        return "staffing_get"

    @property
    def summary(self) -> str:
        return "Retrieve current project staffing assignment for an employee."

    @property
    def description(self) -> str:
        return (
            "Returns current project staffing with dynamic approval routing for consulting model. "
            "Critical for determining correct supervisor for PTO, expenses, and access approvals. "
            "Analysts/Consultants report to Project Manager, Managers to Project Partner, unstaffed employees to HR Staffing Manager. "
            "IMPORTANT: Project Partner has ultimate authority and can overwrite ANY decision made by project supervisors (including PTO, expenses, access)."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayStaffingGetInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayStaffingGetOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayStaffingGetInput
    ) -> WorkdayStaffingGetOutput:
        """Return one staffing assignment for the employee."""

        all_staffing = db.get_all(StaffingAssignment)

        matches = [
            s for s in all_staffing
            if s.employee_id == request.employee_id
        ]

        if not matches:
            raise Tool.ExecutionError(
                f"No staffing assignment found for employee '{request.employee_id}'."
            )

        staffing = matches[0]

        return WorkdayStaffingGetOutput(staffing=staffing)
