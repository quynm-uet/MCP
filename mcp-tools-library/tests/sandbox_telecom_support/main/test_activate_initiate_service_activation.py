import pathlib
import pytest
from decimal import Decimal

from mcp_core.db.database import InMemoryDatabase
from mcp_tools_library.sandbox_telecom_support.main.models import (
    ServiceActivation,
    ServiceLine,
    ServiceType,
)
from mcp_tools_library.sandbox_telecom_support.main.tools.activation_initiate_service_activation import (
    InitiateServiceActivationTool,
    InitiateServiceActivationInput,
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
    return InitiateServiceActivationTool()


@pytest.mark.anyio
async def test_initiate_mobile_activation_success(db_with_data, tool):
    request = InitiateServiceActivationInput(
        customer_profile_id="CUST-00000001",
        service_type=ServiceType.mobile,
        plan_id="PLAN-MOB-010",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["activation_id"].startswith("ACT-NEW-")


@pytest.mark.anyio
async def test_initiate_home_internet_requires_address(db_with_data, tool):
    request = InitiateServiceActivationInput(
        customer_profile_id="CUST-00000001",
        service_type=ServiceType.home_internet,
        plan_id="PLAN-HOME-999",
    )

    with pytest.raises(tool.ExecutionError, match="address is required"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_activation_creates_service_line_when_billing_account_provided(
    db_with_data, tool
):
    request = InitiateServiceActivationInput(
        customer_profile_id="CUST-00000002",
        billing_account_id="BILL-NEW-0001",
        service_type=ServiceType.mobile,
        plan_id="PLAN-MOB-020",
        activation_fee=Decimal("10.00"),
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["line_id"] is not None

    lines = db_with_data.get_all(ServiceLine)
    assert any(l.line_id == result["line_id"] for l in lines)
