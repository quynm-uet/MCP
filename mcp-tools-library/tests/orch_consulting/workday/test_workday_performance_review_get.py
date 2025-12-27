import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_performance_review_get import (
    WorkdayPerformanceReviewGetTool,
    WorkdayPerformanceReviewGetInput,
)
from mcp_tools_library.orch_consulting.workday.models import PerformanceReview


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
    return WorkdayPerformanceReviewGetTool()


@pytest.mark.anyio
async def test_review_get_by_review_id(db_with_data, tool):
    reviews = db_with_data.get_all(PerformanceReview)
    assert len(reviews) > 0

    r = reviews[0]

    input_data = WorkdayPerformanceReviewGetInput(
        employee_id=r.employee_id,
        review_id=r.review_id,
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    review_dict = result["review"]

    assert isinstance(review_dict, dict)
    assert review_dict["review_id"] == r.review_id
    assert review_dict["employee_id"] == r.employee_id


@pytest.mark.anyio
async def test_review_get_most_recent_if_no_review_id(db_with_data, tool):
    reviews = db_with_data.get_all(PerformanceReview)
    assert len(reviews) > 1

    emp_id = reviews[0].employee_id
    reviews_for_emp = [r for r in reviews if r.employee_id == emp_id]
    reviews_for_emp.sort(key=lambda r: r.review_id)

    input_data = WorkdayPerformanceReviewGetInput(
        employee_id=emp_id,
        review_id=None,
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    review_dict = result["review"]
    assert isinstance(review_dict, dict)

    assert review_dict["review_id"] == reviews_for_emp[-1].review_id


@pytest.mark.anyio
async def test_review_get_employee_not_found(db_with_data, tool):
    input_data = WorkdayPerformanceReviewGetInput(
        employee_id="EMP-NOT-REAL",
        review_id=None,
    )

    with pytest.raises(tool.ExecutionError, match="No performance reviews found for employee"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_review_get_review_not_found(db_with_data, tool):
    reviews = db_with_data.get_all(PerformanceReview)
    assert len(reviews) > 0

    emp = reviews[0].employee_id

    input_data = WorkdayPerformanceReviewGetInput(
        employee_id=emp,
        review_id="REV-DOES-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="Review 'REV-DOES-NOT-EXIST' not found"):
        await tool.run_with_validation(db_with_data, input_data)
