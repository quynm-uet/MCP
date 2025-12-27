import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.ncr_api_get_terminal_diagnostics import (
    GetTerminalDiagnosticsTool,
    GetTerminalDiagnosticsInput,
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
    return GetTerminalDiagnosticsTool()


@pytest.mark.anyio
async def test_get_terminal_diagnostics_success(db_with_data, tool):
    """Successfully retrieves diagnostics for an existing terminal."""

    terminal = db_with_data.get_all(POSTerminal)[0]

    request = GetTerminalDiagnosticsInput(
        terminal_id=terminal.terminal_id
    )

    result = await tool.run_with_validation(db_with_data, request)

    diagnostics = result["diagnostics"]
    assert diagnostics["terminal_id"] == terminal.terminal_id
    assert diagnostics["software_version"] == terminal.software_version
    assert diagnostics["card_reader_status"] in list(TerminalStatus)
    assert diagnostics["receipt_printer_status"] in list(TerminalStatus)
    assert diagnostics["scanner_status"] in list(TerminalStatus)
    assert diagnostics["error_codes"] == []


@pytest.mark.anyio
async def test_get_terminal_diagnostics_terminal_not_found(db_with_data, tool):
    """Fails when terminal does not exist."""

    request = GetTerminalDiagnosticsInput(
        terminal_id="POS-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_get_terminal_diagnostics_offline_terminal(db_with_data, tool):
    """Diagnostics are returned even if terminal is offline."""

    terminal = db_with_data.get_all(POSTerminal)[0]
    terminal.status = TerminalStatus.OFFLINE

    request = GetTerminalDiagnosticsInput(
        terminal_id=terminal.terminal_id
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["diagnostics"]["status"] == TerminalStatus.OFFLINE


@pytest.mark.anyio
async def test_get_terminal_diagnostics_schema_shape(db_with_data, tool):
    """Ensures diagnostics payload shape is stable."""

    terminal = db_with_data.get_all(POSTerminal)[0]
    request = GetTerminalDiagnosticsInput(terminal_id=terminal.terminal_id)

    result = await tool.run_with_validation(db_with_data, request)

    assert set(result.keys()) == {"diagnostics"}
    assert set(result["diagnostics"].keys()) == {
        "terminal_id",
        "status",
        "software_version",
        "card_reader_status",
        "receipt_printer_status",
        "scanner_status",
        "error_codes",
    }
