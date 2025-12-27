import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.check_open_cases import (
    CheckOpenCasesTool,
    CheckOpenCasesInput,
)
from mcp_tools_library.sandbox_food_store.models import CaseType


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
    return CheckOpenCasesTool()


@pytest.mark.anyio
async def test_check_open_cases_success(db_with_data, tool):
    result = await tool.run_with_validation(
        db_with_data,
        CheckOpenCasesInput(store_number="STR-00001234"),
    )

    assert "open_cases" in result
    assert len(result["open_cases"]) > 0

    for case in result["open_cases"]:
        assert case["status"] not in ("Resolved", "Closed")


@pytest.mark.anyio
async def test_check_open_cases_with_asset_filter(db_with_data, tool):
    result = await tool.run_with_validation(
        db_with_data,
        CheckOpenCasesInput(
            store_number="STR-00001234",
            asset_id="AST-00012345",
        ),
    )

    assert all(
        c["type"] == "Facilities & Equipment"
        for c in result["open_cases"]
    )


@pytest.mark.anyio
async def test_check_open_cases_with_type_filter(db_with_data, tool):
    result = await tool.run_with_validation(
        db_with_data,
        CheckOpenCasesInput(
            store_number="STR-00001234",
            case_type=CaseType.FACILITIES_EQUIPMENT,
        ),
    )

    assert len(result["open_cases"]) > 0
    assert all(
        c["type"] == CaseType.FACILITIES_EQUIPMENT
        for c in result["open_cases"]
    )


@pytest.mark.anyio
async def test_check_open_cases_empty_result(db_with_data, tool):
    result = await tool.run_with_validation(
        db_with_data,
        CheckOpenCasesInput(
            store_number="STR-00001234",
            asset_id="AST-NOT-EXIST",
        ),
    )

    assert result["open_cases"] == []


@pytest.mark.anyio
async def test_check_open_cases_store_not_found(db_with_data, tool):
    with pytest.raises(Exception) as exc:
        await tool.run_with_validation(
            db_with_data,
            CheckOpenCasesInput(store_number="STR-99999999"),
        )

    assert "not found" in str(exc.value).lower()
