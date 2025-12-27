import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.orch_consulting.workday.tools.workday_training_unenroll import (
    WorkdayTrainingUnenrollTool,
    WorkdayTrainingUnenrollInput,
)
from mcp_tools_library.orch_consulting.workday.models import TrainingEnrollment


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
    return WorkdayTrainingUnenrollTool()


@pytest.mark.anyio
async def test_training_unenroll_success(db_with_data, tool):
    enrollments = db_with_data.get_all(TrainingEnrollment)
    assert len(enrollments) > 0

    target = enrollments[0]

    input_data = WorkdayTrainingUnenrollInput(
        enrollment_id=target.enrollment_id
    )

    result = await tool.run_with_validation(db_with_data, input_data)

    assert isinstance(result, dict)
    assert result["success"] is True

    remaining = db_with_data.get_all(TrainingEnrollment)
    assert target not in remaining


@pytest.mark.anyio
async def test_training_unenroll_not_found(db_with_data, tool):
    input_data = WorkdayTrainingUnenrollInput(
        enrollment_id="ENROLL-DOES-NOT-EXIST"
    )

    with pytest.raises(tool.ExecutionError, match="Enrollment 'ENROLL-DOES-NOT-EXIST' not found"):
        await tool.run_with_validation(db_with_data, input_data)


@pytest.mark.anyio
async def test_training_unenroll_empty_id(db_with_data, tool):
    input_data = WorkdayTrainingUnenrollInput(
        enrollment_id=""
    )

    with pytest.raises(tool.ExecutionError, match="enrollment_id cannot be empty"):
        await tool.run_with_validation(db_with_data, input_data)
