from typing import Type
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import TrainingEnrollment


class WorkdayTrainingUnenrollInput(BaseModel):
    """Input model for workday_training_unenroll."""

    enrollment_id: str = Field(
        ...,
        description="Enrollment ID to cancel.",
        examples=["ENROLL-2025-00789"]
    )


class WorkdayTrainingUnenrollOutput(BaseModel):
    """Output model for workday_training_unenroll."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Whether unenrollment was successful."
    )


class WorkdayTrainingUnenrollTool(Tool):
    """Tool for cancelling a training enrollment."""

    @property
    def name(self) -> str:
        return "training_unenroll"

    @property
    def summary(self) -> str:
        return "Remove an employee from a training course."

    @property
    def description(self) -> str:
        return (
            "Cancels a training enrollment. "
            "Use to cancel training or remove terminated employees from courses."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayTrainingUnenrollInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayTrainingUnenrollOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayTrainingUnenrollInput
    ) -> WorkdayTrainingUnenrollOutput:
        """Delete a training enrollment."""

        if not request.enrollment_id:
            raise Tool.ExecutionError("enrollment_id cannot be empty")

        enrollment = db.get_by_id(TrainingEnrollment, request.enrollment_id)
        if enrollment is None:
            raise Tool.ExecutionError(
                f"Enrollment '{request.enrollment_id}' not found"
            )

        db.delete_by_id(TrainingEnrollment, request.enrollment_id)

        return WorkdayTrainingUnenrollOutput(success=True)
