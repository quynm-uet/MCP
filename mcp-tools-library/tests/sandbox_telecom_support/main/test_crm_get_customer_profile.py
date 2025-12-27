import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import CustomerProfile
from mcp_tools_library.sandbox_telecom_support.main.tools.crm_get_customer_profile import (
    GetCustomerProfileTool,
    GetCustomerProfileInput,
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
    return GetCustomerProfileTool()


@pytest.mark.anyio
async def test_get_customer_profile_by_id(db_with_data, tool):
    request = GetCustomerProfileInput(
        customer_profile_id="CUST-00000001"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["customer_profile"]["customer_profile_id"] == "CUST-00000001"


@pytest.mark.anyio
async def test_get_customer_profile_by_email(db_with_data, tool):
    request = GetCustomerProfileInput(
        email="customer@example.com"
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["customer_profile"]["email"] == "customer@example.com"


@pytest.mark.anyio
async def test_get_customer_profile_priority_id_over_email(db_with_data, tool):
    request = GetCustomerProfileInput(
        customer_profile_id="CUST-00000002",
        email="customer@example.com",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["customer_profile"]["customer_profile_id"] == "CUST-00000002"


@pytest.mark.anyio
async def test_get_customer_profile_not_found(db_with_data, tool):
    request = GetCustomerProfileInput(
        customer_profile_id="CUST-NOT-EXIST"
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
