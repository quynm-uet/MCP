import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.ncr_api_get_terminal_status import (
    GetTerminalStatusTool,
    GetTerminalStatusInput,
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
    return GetTerminalStatusTool()


@pytest.mark.anyio
async def test_get_terminal_status_success_all_terminals(db_with_data, tool):
    """Successfully retrieves all terminals for a store."""

    request = GetTerminalStatusInput(
        store_number="STR-00001234",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["terminals"]) >= 1
    assert all(
        t["store_number"] == "STR-00001234"
        for t in result["terminals"]
    )


@pytest.mark.anyio
async def test_get_terminal_status_success_specific_terminal(db_with_data, tool):
    """Successfully retrieves a specific terminal by terminal_id."""

    request = GetTerminalStatusInput(
        store_number="STR-00001234",
        terminal_id="POS-001",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert len(result["terminals"]) == 1
    assert result["terminals"][0]["terminal_id"] == "POS-001"


@pytest.mark.anyio
async def test_get_terminal_status_terminal_not_found(db_with_data, tool):
    """Fails when terminal does not exist in store."""

    request = GetTerminalStatusInput(
        store_number="STR-00001234",
        terminal_id="POS-DOES-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_get_terminal_status_store_not_found(db_with_data, tool):
    """Fails when store has no terminals configured."""

    request = GetTerminalStatusInput(
        store_number="STR-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
