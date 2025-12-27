import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.ncr_api_restart_terminal import (
    RestartTerminalTool,
    RestartTerminalInput,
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
    return RestartTerminalTool()


@pytest.mark.anyio
async def test_restart_terminal_success(db_with_data, tool):
    """Successfully restarts an online terminal."""

    terminal = next(
        t
        for t in db_with_data.get_all(POSTerminal)
        if t.status == TerminalStatus.ONLINE
    )

    request = RestartTerminalInput(
        terminal_id=terminal.terminal_id
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["success"] is True
    assert result["estimated_downtime_minutes"] == 3

    updated = next(
        t
        for t in db_with_data.get_all(POSTerminal)
        if t.terminal_id == terminal.terminal_id
    )
    assert updated.status == TerminalStatus.MAINTENANCE


@pytest.mark.anyio
async def test_restart_terminal_not_found(db_with_data, tool):
    """Fails when terminal does not exist."""

    request = RestartTerminalInput(
        terminal_id="POS-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_restart_terminal_already_offline(db_with_data, tool):
    """Fails when terminal is already offline."""

    terminal = db_with_data.get_all(POSTerminal)[0]
    terminal.status = TerminalStatus.OFFLINE

    request = RestartTerminalInput(
        terminal_id=terminal.terminal_id
    )

    with pytest.raises(tool.ExecutionError, match="offline|maintenance"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_restart_terminal_idempotency_guard(db_with_data, tool):
    """Second restart attempt while in maintenance is rejected."""

    terminal = next(
        t
        for t in db_with_data.get_all(POSTerminal)
        if t.status == TerminalStatus.ONLINE
    )

    request = RestartTerminalInput(
        terminal_id=terminal.terminal_id
    )

    await tool.run_with_validation(db_with_data, request)

    with pytest.raises(tool.ExecutionError, match="offline|maintenance"):
        await tool.run_with_validation(db_with_data, request)
