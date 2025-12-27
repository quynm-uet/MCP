import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import CustomerProfile
from mcp_tools_library.sandbox_telecom_support.main.tools.crm_update_customer_profile import (
    UpdateCustomerProfileTool,
    UpdateCustomerProfileInput,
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
    return UpdateCustomerProfileTool()


@pytest.mark.anyio
async def test_update_customer_profile_success(db_with_data, tool):
    request = UpdateCustomerProfileInput(
        customer_profile_id="CUST-00000001",
        preferences_paperless_billing=False,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["customer_profile"]["preferences_paperless_billing"] is False

    profile = db_with_data.get_by_id(
        CustomerProfile,
        "CUST-00000001",
    )

    assert profile.preferences_paperless_billing is False


@pytest.mark.anyio
async def test_update_customer_profile_not_found(db_with_data, tool):
    request = UpdateCustomerProfileInput(
        customer_profile_id="CUST-NOT-EXIST",
        billing_city="Nowhere",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
