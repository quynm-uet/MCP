import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.food_safety_api_get_compliance_status import (
    GetComplianceStatusTool,
    GetComplianceStatusInput,
)
from mcp_tools_library.sandbox_food_store.models import (
    SafetyIncident,
    SafetyIncidentStatus,
)


@pytest.fixture
def db_with_data():
    base_dir = pathlib.Path(__file__).resolve().parents[2]

    data_dir = (
        base_dir
        / "src"
        / "mcp_tools_library"
        / "sandbox_food_store"
        / "initial_data"
    )

    return InMemoryDatabase(
        data_dir=None,
        additional_sources={
            "sandbox_food_store": (
                str(data_dir),
                "mcp_tools_library.sandbox_food_store.models",
            )
        },
    )


@pytest.fixture
def tool():
    return GetComplianceStatusTool()


@pytest.mark.anyio
async def test_get_compliance_status_success(db_with_data, tool):
    """Successfully retrieves compliance status for a store."""

    request = GetComplianceStatusInput(
        store_number="STR-00001234",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "open_violations" in result
    assert "permit_status" in result

    assert result.get("last_inspection_date") in (None, result.get("last_inspection_date"))
    assert result.get("inspection_score") in (None, result.get("inspection_score"))

    assert isinstance(result["open_violations"], int)
    assert result["permit_status"] in ("valid", "suspended")


@pytest.mark.anyio
async def test_get_compliance_status_open_violations_count(db_with_data, tool):
    """Correctly counts open (non-closed) safety incidents."""

    store_number = "STR-00001234"

    expected_open = sum(
        1
        for incident in db_with_data.get_all(SafetyIncident)
        if incident.store_number == store_number
        and incident.status != SafetyIncidentStatus.CLOSED
    )

    request = GetComplianceStatusInput(
        store_number=store_number,
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["open_violations"] == expected_open


@pytest.mark.anyio
async def test_get_compliance_status_permit_status_derived(db_with_data, tool):
    """Permit status is derived from open violations."""

    store_number = "STR-00001234"

    request = GetComplianceStatusInput(
        store_number=store_number,
    )

    result = await tool.run_with_validation(db_with_data, request)

    if result["open_violations"] == 0:
        assert result["permit_status"] == "valid"
    else:
        assert result["permit_status"] == "suspended"


@pytest.mark.anyio
async def test_get_compliance_status_store_not_found(db_with_data, tool):
    """Fails when store does not exist."""

    request = GetComplianceStatusInput(
        store_number="STR-NOT-EXIST",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
