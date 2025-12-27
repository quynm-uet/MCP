import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.ncr_api_get_peripheral_status import (
    GetPeripheralStatusTool,
    GetPeripheralStatusInput,
)
from mcp_tools_library.sandbox_food_store.models import (
    POSTerminal,
    TerminalStatus,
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
    return GetPeripheralStatusTool()


@pytest.mark.anyio
async def test_get_peripheral_status_success(db_with_data, tool):
    """Successfully retrieves peripheral status for existing terminal."""

    terminal = db_with_data.get_all(POSTerminal)[0]

    request = GetPeripheralStatusInput(
        terminal_id=terminal.terminal_id
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["card_reader_status"] == terminal.card_reader_status
    assert result["receipt_printer_status"] == terminal.receipt_printer_status
    assert result["scanner_status"] == terminal.scanner_status


@pytest.mark.anyio
async def test_get_peripheral_status_terminal_not_found(db_with_data, tool):
    """Fails when terminal does not exist."""

    request = GetPeripheralStatusInput(
        terminal_id="POS-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_get_peripheral_status_offline_terminal(db_with_data, tool):
    """Peripheral status is returned even if terminal is offline."""

    terminal = db_with_data.get_all(POSTerminal)[0]
    terminal.status = TerminalStatus.OFFLINE

    request = GetPeripheralStatusInput(
        terminal_id=terminal.terminal_id
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["card_reader_status"] in list(TerminalStatus)
    assert result["receipt_printer_status"] in list(TerminalStatus)
    assert result["scanner_status"] in list(TerminalStatus)


@pytest.mark.anyio
async def test_get_peripheral_status_schema_shape(db_with_data, tool):
    """Ensures output schema shape is stable."""

    terminal = db_with_data.get_all(POSTerminal)[0]
    request = GetPeripheralStatusInput(terminal_id=terminal.terminal_id)

    result = await tool.run_with_validation(db_with_data, request)

    assert set(result.keys()) == {
        "card_reader_status",
        "receipt_printer_status",
        "scanner_status",
    }
