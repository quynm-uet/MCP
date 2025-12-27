import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.kronos_api_approve_time_correction import (
    ApproveTimeCorrectionTool,
    ApproveTimeCorrectionInput,
)
from mcp_tools_library.sandbox_food_store.models import (
    TimeCorrection,
    TimeCorrectionStatus,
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


@pytest.mark.anyio
async def test_approve_time_correction_success(db_with_data):
    tool = ApproveTimeCorrectionTool()

    pending = next(
        c for c in db_with_data.get_all(TimeCorrection)
        if c.status == TimeCorrectionStatus.PENDING
    )

    result = await tool.run(
        db_with_data,
        ApproveTimeCorrectionInput(
            correction_id=pending.id,
            approver_id="EMP-00099999",
        ),
    )

    updated = db_with_data.get_by_id(TimeCorrection, pending.id)

    assert updated.status == TimeCorrectionStatus.APPROVED
    assert updated.approver_id == "EMP-00099999"
    assert updated.approved_date is not None
    assert result.success is True
    assert result.status == TimeCorrectionStatus.APPROVED


@pytest.mark.anyio
async def test_approve_time_correction_not_found(db_with_data):
    tool = ApproveTimeCorrectionTool()

    with pytest.raises(Exception):
        await tool.run(
            db_with_data,
            ApproveTimeCorrectionInput(
                correction_id="COR-DOES-NOT-EXIST",
                approver_id="EMP-00099999",
            ),
        )


@pytest.mark.anyio
async def test_approve_time_correction_already_processed(db_with_data):
    tool = ApproveTimeCorrectionTool()

    processed = next(
        c for c in db_with_data.get_all(TimeCorrection)
        if c.status != TimeCorrectionStatus.PENDING
    )

    with pytest.raises(Exception):
        await tool.run(
            db_with_data,
            ApproveTimeCorrectionInput(
                correction_id=processed.id,
                approver_id="EMP-00099999",
            ),
        )
