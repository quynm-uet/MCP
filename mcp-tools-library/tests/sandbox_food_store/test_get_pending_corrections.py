import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_food_store.tools.kronos_api_get_pending_corrections import (
    GetPendingCorrectionsTool,
    GetPendingCorrectionsInput,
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

    assert data_dir.exists()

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
    return GetPendingCorrectionsTool()


@pytest.mark.anyio
async def test_get_pending_corrections_success(db_with_data, tool):
    request = GetPendingCorrectionsInput(
        store_number="STR-00001234"
    )

    result = await tool.run_with_validation(db_with_data, request)

    corrections = result["corrections"]

    assert isinstance(corrections, list)
    assert len(corrections) >= 1

    for c in corrections:
        assert c["store_number"] == "STR-00001234"
        assert c["status"] == "pending"


@pytest.mark.anyio
async def test_get_pending_corrections_store_not_found(db_with_data, tool):
    request = GetPendingCorrectionsInput(
        store_number="STR-NOT-EXIST"
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
