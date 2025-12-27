import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import NetworkIncident, ServiceType
from mcp_tools_library.sandbox_telecom_support.main.tools.network_get_network_incidents import (
    GetNetworkIncidentsTool,
    GetNetworkIncidentsInput,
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
    return GetNetworkIncidentsTool()


@pytest.mark.anyio
async def test_get_incidents_by_zip_code(db_with_data, tool):
    request = GetNetworkIncidentsInput(zip_code="60601")
    result = await tool.run_with_validation(db_with_data, request)

    assert all(
        "60601" in i["affected_zip_codes"]
        for i in result["incidents"]
    )


@pytest.mark.anyio
async def test_get_incidents_by_service_type(db_with_data, tool):
    request = GetNetworkIncidentsInput(
        service_type=ServiceType.mobile
    )
    result = await tool.run_with_validation(db_with_data, request)

    assert all(
        i["service_type"] == ServiceType.mobile
        for i in result["incidents"]
    )
