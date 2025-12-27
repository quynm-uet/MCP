import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_performance_reviews_query import (
    WorkdayPerformanceReviewsQueryTool,
    WorkdayPerformanceReviewsQueryInput,
)
from mcp_tools_library.orch_consulting.workday.models import PerformanceReview, ReviewStatus


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).parents[3]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "orch_consulting"
        / "workday"
        / "initial_data"
    )

    return InMemoryDatabase(
        additional_sources={
            "workday": (
                str(data_dir),
                "mcp_tools_library.orch_consulting.workday.models",
            )
        }
    )


@pytest.fixture
def tool():
    return WorkdayPerformanceReviewsQueryTool()


@pytest.mark.anyio
async def test_reviews_query_filter_by_status(db_with_data, tool):
    reviews = db_with_data.get_all(PerformanceReview)
    assert len(reviews) > 0

    statuses = set(r.review_status.value for r in reviews)
    target_status = next(iter(statuses))

    input_data = WorkdayPerformanceReviewsQueryInput(
        status=target_status,
        reviewer_id=None,
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert "reviews" in result

    for r in result["reviews"]:
        assert r["review_status"] == target_status


@pytest.mark.anyio
async def test_reviews_query_filter_by_reviewer(db_with_data, tool):
    reviews = db_with_data.get_all(PerformanceReview)
    assert len(reviews) > 0

    reviewer_id = reviews[0].reviewer_id

    input_data = WorkdayPerformanceReviewsQueryInput(
        status=None,
        reviewer_id=reviewer_id,
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert "reviews" in result

    for r in result["reviews"]:
        assert r["reviewer_id"] == reviewer_id


@pytest.mark.anyio
async def test_reviews_query_no_matches(db_with_data, tool):
    input_data = WorkdayPerformanceReviewsQueryInput(
        status="Complete",
        reviewer_id="EMP-NOT-REAL",
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert result["reviews"] == []
