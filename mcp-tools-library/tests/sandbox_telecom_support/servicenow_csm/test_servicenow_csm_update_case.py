import pathlib
from mcp_core.db.database import InMemoryDatabase
import pytest

from mcp_tools_library.sandbox_telecom_support.servicenow_csm.tools.update_case import (
    UpdateCaseTool,
    UpdateCaseInput,
)
from mcp_tools_library.sandbox_telecom_support.servicenow_csm.models import (
    CaseState,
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
    return UpdateCaseTool()


@pytest.mark.anyio
async def test_update_case_append_comment(db_with_data, tool):
    request = UpdateCaseInput(
        number="CS0000001",
        comment="Customer confirmed fix",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["case"]["comments"][-1] == "Customer confirmed fix"


@pytest.mark.anyio
async def test_update_case_resolve_requires_close_notes(db_with_data, tool):
    request = UpdateCaseInput(
        number="CS0000001",
        state=CaseState.RESOLVED,
    )

    with pytest.raises(tool.ExecutionError, match="missing_close_notes"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_update_case_resolve_sets_timestamp(db_with_data, tool):
    request = UpdateCaseInput(
        number="CS0000001",
        state=CaseState.RESOLVED,
        close_notes="Issue resolved successfully",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["case"]["resolved_at"] == "2025-10-01T13:00:15Z"


@pytest.mark.anyio
async def test_update_case_with_custom_fields(db_with_data, tool):
    """Test that custom fields (u_*) can be updated."""
    # First update: add custom fields
    request = UpdateCaseInput(
        number="CS0000001",
        **{
            "u_service_type_tag": "Mobile Service",
            "u_request_type_tag": "Billing Inquiry"
        }
    )

    result = await tool.run_with_validation(db_with_data, request)
    
    # Verify custom fields are added
    assert result["case"]["u_service_type_tag"] == "Mobile Service"
    assert result["case"]["u_request_type_tag"] == "Billing Inquiry"
    
    # Second update: change one custom field
    request2 = UpdateCaseInput(
        number="CS0000001",
        **{"u_request_type_tag": "Billing Dispute"}
    )
    
    result2 = await tool.run_with_validation(db_with_data, request2)
    
    # Verify updated field changed, other field remains
    assert result2["case"]["u_service_type_tag"] == "Mobile Service"  # Unchanged
    assert result2["case"]["u_request_type_tag"] == "Billing Dispute"  # Updated
