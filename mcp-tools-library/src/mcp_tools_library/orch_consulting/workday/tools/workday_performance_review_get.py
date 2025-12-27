from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PerformanceReview


class WorkdayPerformanceReviewGetInput(BaseModel):
    """Input model for workday_performance_review_get."""

    employee_id: str = Field(
        ...,
        description="Employee ID (reviewee).",
        examples=["EMP-00123"]
    )
    review_id: Optional[str] = Field(
        None,
        description="Review ID. If null, the most recent review is returned.",
        examples=["REV-2025-Q4-00123"]
    )


class WorkdayPerformanceReviewGetOutput(BaseModel):
    """Output model for workday_performance_review_get."""

    model_config = ConfigDict(extra="forbid")

    review: PerformanceReview = Field(
        ...,
        description="Performance review record."
    )


class WorkdayPerformanceReviewGetTool(Tool):
    """Retrieve a performance review record by ID or latest cycle."""

    @property
    def name(self) -> str:
        return "performance_review_get"

    @property
    def summary(self) -> str:
        return "Retrieve a performance review by ID."

    @property
    def description(self) -> str:
        return (
            "Returns a specific performance review record. "
            "If review_id is null, returns the most recent review for the employee. "
            "Use to retrieve past reviews or recover drafts."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayPerformanceReviewGetInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayPerformanceReviewGetOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayPerformanceReviewGetInput
    ) -> WorkdayPerformanceReviewGetOutput:
        """Retrieve either a specific performance review or the most recent one."""

        all_reviews = db.get_all(PerformanceReview)

        employee_reviews = [
            r for r in all_reviews
            if r.employee_id == request.employee_id
        ]

        if not employee_reviews:
            raise Tool.ExecutionError(
                f"No performance reviews found for employee '{request.employee_id}'."
            )

        if request.review_id:
            match = next(
                (r for r in employee_reviews if r.review_id == request.review_id),
                None
            )
            if match is None:
                raise Tool.ExecutionError(
                    f"Review '{request.review_id}' not found for employee '{request.employee_id}'."
                )
            return WorkdayPerformanceReviewGetOutput(review=match)

        def review_sort_key(r: PerformanceReview):
            return (
                r.last_saved_at or "",
                r.review_cycle or "",
            )

        most_recent = sorted(employee_reviews, key=review_sort_key, reverse=True)[0]

        return WorkdayPerformanceReviewGetOutput(review=most_recent)
