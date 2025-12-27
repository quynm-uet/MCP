import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.tools.device_initiate_device_replacement import (
    InitiateDeviceReplacementTool,
    InitiateDeviceReplacementInput,
)
from mcp_tools_library.sandbox_telecom_support.main.models import Device, DeviceStatus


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
            "sandbox_telecom_support": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    return InitiateDeviceReplacementTool()


@pytest.mark.anyio
async def test_replacement_under_warranty(db_with_data, tool):
    request = InitiateDeviceReplacementInput(
        device_id="DEV-00000002",
        replacement_reason="Defect",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["replacement_cost"] == 0.0
    assert result["requires_device_return"] is True

    device = next(
        d for d in db_with_data.get_all(Device)
        if d.device_id == "DEV-00000002"
    )

    assert device.device_status == DeviceStatus.replaced


@pytest.mark.anyio
async def test_replacement_under_protection_plan(db_with_data, tool):
    request = InitiateDeviceReplacementInput(
        device_id="DEV-00000002",
        replacement_reason="Accidental damage",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["replacement_cost"] == 0.0 or result["replacement_cost"] == 99.0


@pytest.mark.anyio
async def test_replacement_not_eligible(db_with_data, tool):
    request = InitiateDeviceReplacementInput(
        device_id="DEV-00000001",
        replacement_reason="Expired warranty",
    )

    with pytest.raises(tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_replacement_device_not_found(db_with_data, tool):
    request = InitiateDeviceReplacementInput(
        device_id="DEV-NOT-EXIST",
        replacement_reason="Whatever",
    )

    with pytest.raises(tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request)
