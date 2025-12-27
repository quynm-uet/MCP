import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import ServiceType
from mcp_tools_library.sandbox_telecom_support.main.tools.network_get_coverage_info import (
    GetCoverageInfoTool,
    GetCoverageInfoInput,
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
    return GetCoverageInfoTool()


@pytest.mark.anyio
async def test_get_coverage_info_found(db_with_data, tool):
    request = GetCoverageInfoInput(
        zip_code="60601",
        service_type=ServiceType.home_internet,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["coverage_info"] is not None
    assert result["coverage_info"]["zip_code"] == "60601"


@pytest.mark.anyio
async def test_get_coverage_info_not_found(db_with_data, tool):
    request = GetCoverageInfoInput(
        zip_code="99999",
        service_type=ServiceType.mobile,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result == {}
