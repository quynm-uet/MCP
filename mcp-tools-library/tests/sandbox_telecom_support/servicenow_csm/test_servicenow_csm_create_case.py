import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_telecom_support.servicenow_csm.models import CustomerServiceCase
from mcp_tools_library.sandbox_telecom_support.servicenow_csm.tools.create_case import (
    CreateCaseTool,
    CreateCaseInput,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[3]
    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_telecom_support"
        / "servicenow_csm"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "servicenow_csm": (
                str(data_dir),
                "mcp_tools_library.sandbox_telecom_support.servicenow_csm.models",
            )
        },
    )


@pytest.fixture
def tool():
    return CreateCaseTool()


@pytest.mark.anyio
async def test_create_case_success_minimal(db_with_data, tool):
    request = CreateCaseInput(
        short_description="New VPN issue",
        category=1,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["case"]["number"] == "CS0000006"
    assert result["case"]["state"] == 1
    assert result["case"]["priority"] == 4

    cases = db_with_data.get_all(CustomerServiceCase)
    assert len(cases) == 6


@pytest.mark.anyio
async def test_create_case_with_consumer(db_with_data, tool):
    request = CreateCaseInput(
        short_description="Login problem",
        category=0,
        consumer="11111111111111111111111111111111",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["case"]["consumer"] == "11111111111111111111111111111111"


@pytest.mark.anyio
async def test_create_case_priority_matrix(db_with_data, tool):
    request = CreateCaseInput(
        short_description="Critical outage",
        category=1,
        impact=1,
        urgency=1,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["case"]["priority"] == 1


@pytest.mark.anyio
async def test_create_case_missing_required_field(db_with_data, tool):
    request = CreateCaseInput(category=1)

    with pytest.raises(tool.ExecutionError):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_create_case_consumer_not_found(db_with_data, tool):
    request = CreateCaseInput(
        short_description="Ghost user",
        category=1,
        consumer="does-not-exist",
    )

    with pytest.raises(tool.ExecutionError, match="consumer_not_found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_create_case_deterministic_sys_id(db_with_data, tool):
    """Test that sys_id generation is deterministic and repeatable."""
    request = CreateCaseInput(
        short_description="Test case for repeatability",
        category=1,
    )

    # Create first case
    result1 = await tool.run_with_validation(db_with_data, request)
    sys_id_1 = result1["case"]["sys_id"]

    # Create second case
    result2 = await tool.run_with_validation(db_with_data, request)
    sys_id_2 = result2["case"]["sys_id"]

    # sys_id should be deterministic: casenew + counter
    assert sys_id_1.startswith("casenew")
    assert sys_id_2.startswith("casenew")
    
    # sys_id should be 32 characters (hex format)
    assert len(sys_id_1) == 32
    assert len(sys_id_2) == 32
    
    # IDs should be sequential and different
    assert sys_id_1 != sys_id_2
    
    # Verify format is deterministic (PREFIX + zero-padded hex)
    assert sys_id_1 == "casenew0000000000000000000000000"
    assert sys_id_2 == "casenew0000000000000000000000001"


@pytest.mark.anyio
async def test_create_case_with_custom_fields(db_with_data, tool):
    """Test that custom fields (u_*) are saved and retrieved correctly."""
    request = CreateCaseInput(
        short_description="Network connectivity issue",
        category=1,
        impact=1,
        urgency=2,
        **{
            "u_service_type_tag": "Mobile Service",
            "u_request_type_tag": "Network Issue",
            "u_account_type": "B2C Individual Subscriber"
        }
    )

    result = await tool.run_with_validation(db_with_data, request)
    case = result["case"]

    # Verify custom fields are saved
    assert case["u_service_type_tag"] == "Mobile Service"
    assert case["u_request_type_tag"] == "Network Issue"
    assert case["u_account_type"] == "B2C Individual Subscriber"
    
    # Verify standard fields still work
    assert case["category"] == 1
    assert case["priority"] == 2  # HIGH (impact=1, urgency=2)
    
    # Verify case is in database with custom fields
    cases = db_with_data.get_all(CustomerServiceCase)
    saved_case = next(c for c in cases if c.number == case["number"])
    assert saved_case.u_service_type_tag == "Mobile Service"
    assert saved_case.u_request_type_tag == "Network Issue"
    assert saved_case.u_account_type == "B2C Individual Subscriber"
