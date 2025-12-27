"""Tests for update_account_modification_status tool."""

import pathlib

import pytest
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.main.models import (
    AccountModification,
    ModificationStatus,
)
from mcp_tools_library.sandbox_telecom_support.main.tools.account_update_account_modification_status import (
    UpdateAccountModificationStatusTool,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[3]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_telecom_support"
        / "main"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "account": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    return UpdateAccountModificationStatusTool()


@pytest.mark.anyio
async def test_approve_pending_modification(db_with_data, tool):
    request = {
        "modification_id": "MOD-00000001",
        "modification_status": "Approved",
        "approved_by": "agent-12345",
    }

    result = await tool.run_with_validation(db_with_data, request)
    mod = result["modification"]

    assert mod["modification_status"] == "Approved"
    assert mod["approved_by"] == "agent-12345"
    assert mod["approved_at"] is not None


@pytest.mark.anyio
async def test_reject_pending_modification(db_with_data, tool):
    request = {
        "modification_id": "MOD-00000001",
        "modification_status": "Rejected",
        "approved_by": "agent-12345",
    }

    result = await tool.run_with_validation(db_with_data, request)
    mod = result["modification"]

    assert mod["modification_status"] == "Rejected"


@pytest.mark.anyio
async def test_cancel_pending_modification(db_with_data, tool):
    request = {
        "modification_id": "MOD-00000001",
        "modification_status": "Cancelled",
    }

    result = await tool.run_with_validation(db_with_data, request)
    mod = result["modification"]

    assert mod["modification_status"] == "Cancelled"


@pytest.mark.anyio
async def test_complete_approved_modification(db_with_data, tool):
    request = {
        "modification_id": "MOD-00000002",
        "modification_status": "Completed",
    }

    result = await tool.run_with_validation(db_with_data, request)
    mod = result["modification"]

    assert mod["modification_status"] == "Completed"
    assert mod["completed_at"] is not None


@pytest.mark.anyio
async def test_multi_step_workflow(db_with_data, tool):
    approve_request = {
        "modification_id": "MOD-00000004",
        "modification_status": "Approved",
        "approved_by": "agent-12345",
    }

    approve_result = await tool.run_with_validation(db_with_data, approve_request)
    approve_mod = approve_result["modification"]
    assert approve_mod["modification_status"] == "Approved"

    complete_request = {
        "modification_id": "MOD-00000004",
        "modification_status": "Completed",
    }

    complete_result = await tool.run_with_validation(db_with_data, complete_request)
    complete_mod = complete_result["modification"]
    assert complete_mod["modification_status"] == "Completed"


@pytest.mark.anyio
async def test_invalid_status_transition(db_with_data, tool):
    request = {
        "modification_id": "MOD-00000002",
        "modification_status": "Pending",
    }

    with pytest.raises(Tool.ExecutionError) as exc:
        await tool.run_with_validation(db_with_data, request)

    assert "Invalid status transition" in str(exc.value)


@pytest.mark.anyio
async def test_nonexistent_modification(db_with_data, tool):
    request = {
        "modification_id": "MOD-99999999",
        "modification_status": "Approved",
    }

    with pytest.raises(Tool.ExecutionError) as exc:
        await tool.run_with_validation(db_with_data, request)

    assert "Account modification not found" in str(exc.value)


@pytest.mark.anyio
async def test_update_with_explicit_completed_at(db_with_data, tool):
    request = {
        "modification_id": "MOD-00000002",
        "modification_status": "Completed",
        "completed_at": "2024-11-15T12:00:00Z",
    }

    result = await tool.run_with_validation(db_with_data, request)
    mod = result["modification"]

    assert mod["completed_at"] == "2024-11-15T12:00:00+00:00"


@pytest.mark.anyio
async def test_update_persists_in_database(db_with_data, tool):
    request = {
        "modification_id": "MOD-00000003",
        "modification_status": "Rejected",
        "approved_by": "agent-12345",
    }

    await tool.run_with_validation(db_with_data, request)

    modification = db_with_data.get_by_id(
        AccountModification, "MOD-00000003"
    )

    assert modification.modification_status == ModificationStatus.REJECTED
    assert modification.approved_by == "agent-12345"
