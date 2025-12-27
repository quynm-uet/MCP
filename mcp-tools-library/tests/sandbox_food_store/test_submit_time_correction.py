import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.models import (
    TimeCorrection,
    TimeCorrectionStatus,
)
from mcp_tools_library.sandbox_food_store.tools.kronos_api_submit_time_correction import (
    SubmitTimeCorrectionTool,
    SubmitTimeCorrectionInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[2]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        },
    )


@pytest.fixture
def tool():
    return SubmitTimeCorrectionTool()


@pytest.mark.anyio
async def test_submit_time_correction_success(db_with_data, tool):
    request = SubmitTimeCorrectionInput(
        employee_id="EMP-00012345",
        store_number="STR-00001234",
        date="2025-12-05",
        correction_type="missed_clock_in",
        correct_time="08:00",
        reason="Employee forgot to clock in",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["correction_id"].startswith("COR-")
    assert result["status"] == TimeCorrectionStatus.PENDING

    corrections = db_with_data.get_all(TimeCorrection)
    created = next(
        c for c in corrections if c.id == result["correction_id"]
    )

    assert created.employee_id == request.employee_id
    assert created.store_number == request.store_number
    assert created.status == TimeCorrectionStatus.PENDING
    assert created.correct_time == "08:00"
