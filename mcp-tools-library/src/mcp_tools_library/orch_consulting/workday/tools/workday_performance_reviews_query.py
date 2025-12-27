from typing import Type, Optional, List
from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import PerformanceReview, ReviewStatus


class WorkdayPerformanceReviewsQueryInput(BaseModel):
    """Input model for workday_performance_reviews_query."""

    status: Optional[ReviewStatus] = Field(
        None,
        description="Filter by review status.",
        examples=["Draft"]
    )
    reviewer_id: Optional[str] = Field(
        None,
        description="Filter by reviewer employee ID.",
        examples=["EMP-00456"]
    )


class WorkdayPerformanceReviewsQueryOutput(BaseModel):
    """Output model for workday_performance_reviews_query."""

    model_config = ConfigDict(extra="forbid")

    reviews: List[PerformanceReview] = Field(
        ...,
        description="Array of matching performance reviews."
    )


class WorkdayPerformanceReviewsQueryTool(Tool):
    """Query performance reviews with filters."""

    @property
    def name(self) -> str:
        return "performance_reviews_query"

    @property
    def summary(self) -> str:
        return "Query performance reviews with filters."

    @property
    def description(self) -> str:
        return (
            "Returns list of performance reviews matching specified filters. "
            "Use to find incomplete reviews, reviews by status, or reviews for a specific reviewer."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return WorkdayPerformanceReviewsQueryInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return WorkdayPerformanceReviewsQueryOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: WorkdayPerformanceReviewsQueryInput
    ) -> WorkdayPerformanceReviewsQueryOutput:
        """Execute the performance reviews query."""

        all_reviews = db.get_all(PerformanceReview)

        filtered = []
        for review in all_reviews:
            if request.status and review.review_status != request.status:
                continue
            if request.reviewer_id and review.reviewer_id != request.reviewer_id:
                continue
            filtered.append(review)

        return WorkdayPerformanceReviewsQueryOutput(reviews=filtered)
