import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.main.models import Device
from mcp_tools_library.sandbox_telecom_support.main.tools.device_get_device_info import (
    GetDeviceInfoTool,
    GetDeviceInfoInput,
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
            "crm": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.main.models",
            )
        },
    )


@pytest.fixture
def tool():
    return GetDeviceInfoTool()


# ---------------------------------------------------------------------------
# Success cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_device_info_by_device_id(db_with_data, tool):
    """Device is returned when queried by device_id."""

    request = GetDeviceInfoInput(
        device_id="DEV-00000001",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "device" in result
    assert result["device"] is not None
    assert result["device"]["device_id"] == "DEV-00000001"
    assert result["device"]["device_model"] == "iPhone 13"


@pytest.mark.anyio
async def test_get_device_info_by_line_id(db_with_data, tool):
    """Device is returned when queried by line_id."""

    request = GetDeviceInfoInput(
        line_id="LINE-0002",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["device"] is not None
    assert result["device"]["line_id"] == "LINE-0002"
    assert result["device"]["device_model"] == "iPhone 14"


@pytest.mark.anyio
async def test_get_device_info_by_imei(db_with_data, tool):
    """Device is returned when queried by IMEI."""

    request = GetDeviceInfoInput(
        imei="333333333333333",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["device"] is not None
    assert result["device"]["imei"] == "333333333333333"
    assert result["device"]["device_manufacturer"] == "Samsung"


@pytest.mark.anyio
async def test_get_device_info_by_serial_number(db_with_data, tool):
    """Device is returned when queried by serial number."""

    request = GetDeviceInfoInput(
        serial_number="SN-IPAD-004",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["device"] is not None
    assert result["device"]["device_category"] == "Tablet"
    assert result["device"]["device_model"] == "iPad Air"


# ---------------------------------------------------------------------------
# Priority logic
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_device_info_identifier_priority(db_with_data, tool):
    """
    device_id has priority over other identifiers.
    """

    request = GetDeviceInfoInput(
        device_id="DEV-00000003",
        imei="111111111111111",  # belongs to another device
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["device"] is not None
    assert result["device"]["device_id"] == "DEV-00000003"
    assert result["device"]["device_model"] == "Galaxy S21"


# ---------------------------------------------------------------------------
# Not found cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_device_info_not_found(db_with_data, tool):
    """Returns null device when no matching device exists."""

    request = GetDeviceInfoInput(
        device_id="DEV-NOT-EXIST",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result == {}


@pytest.mark.anyio
async def test_get_device_info_no_identifiers(db_with_data, tool):
    """
    No identifiers provided → no match → null device.
    """

    request = GetDeviceInfoInput()

    result = await tool.run_with_validation(db_with_data, request)

    assert result == {}


# ---------------------------------------------------------------------------
# Database integrity check
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_device_info_does_not_modify_database(db_with_data, tool):
    """Tool must not mutate database state."""

    before = db_with_data.get_all(Device)

    request = GetDeviceInfoInput(
        device_id="DEV-00000002",
    )

    await tool.run_with_validation(db_with_data, request)

    after = db_with_data.get_all(Device)

    assert len(before) == len(after)
    assert before == after
