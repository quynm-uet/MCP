from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import Employee, TrainingEnrollment, EnrollmentStatus
from datetime import datetime


class WorkdayTrainingEnrollInput(BaseModel):
    """Input model for workday_training_enroll."""

    employee_id: str = Field(
        ...,
        description="Employee ID.",
        examples=["EMP-00123"]
    )
    course_id: str = Field(
        ...,
        description="Course identifier.",
        examples=["COURSE-2025-001"]
    )
    scheduled_date: str = Field(
        ...,
        description="Scheduled course date (ISO-8601).",
        examples=["2025-12-15"]
    )


class WorkdayTrainingEnrollOutput(BaseModel):
    """Output model for workday_training_enroll."""

    model_config = ConfigDict(extra="forbid")

    enrollment_id: str = Field(
        ...,
        description="Unique identifier for created training enrollment."
    )


class WorkdayTrainingEnrollTool(Tool):
    """Enroll an employee in a training course."""

    @property
    def name(self) -> str:
        return "training_enroll"

    @property
    def summary(self) -> str:
        return "Enroll an employee in a training course."

    @property
    def description(self) -> str:
        return (
            "Creates a new training enrollment for an employee. "
            "Use to sign up for training courses."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayTrainingEnrollInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayTrainingEnrollOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayTrainingEnrollInput
    ) -> WorkdayTrainingEnrollOutput:
        """Create a training enrollment."""

        if not request.course_id:
            raise Tool.ExecutionError("course_id cannot be empty")

        employees = db.get_all(Employee)
        if not any(e.employee_id == request.employee_id for e in employees):
            raise Tool.ExecutionError(f"Employee '{request.employee_id}' not found")

        today = datetime.utcnow().strftime("%Y%m%d")
        existing = db.get_all(TrainingEnrollment)
        seq = len(existing) + 1
        enrollment_id = f"ENROLL-{today}-{seq:05d}"

        enrollment = TrainingEnrollment(
            enrollment_id=enrollment_id,
            employee_id=request.employee_id,
            course_id=request.course_id,
            course_name=None,
            scheduled_date=request.scheduled_date,
            enrollment_status=EnrollmentStatus.ENROLLED,
            instructor=None,
            participant_teams_ids=None,
            capacity=None,
            industry_focus=None,
            cancellation_reason=None,
        )

        db.create(enrollment)

        return WorkdayTrainingEnrollOutput(enrollment_id=enrollment_id)
