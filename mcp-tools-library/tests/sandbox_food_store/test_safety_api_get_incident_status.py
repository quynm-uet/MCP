import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.safety_api_get_incident_status import (
    GetIncidentStatusTool,
    GetIncidentStatusInput,
)
from mcp_tools_library.sandbox_food_store.models import SafetyIncident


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
    return GetIncidentStatusTool()


@pytest.mark.anyio
async def test_get_incident_status_success(db_with_data, tool):
    """Returns incident data for existing incident."""

    incident = next(
        iter(db_with_data.get_all(SafetyIncident)),
        None,
    )

    assert incident is not None, "Sanity check failed: no incidents in initial_data"

    request = GetIncidentStatusInput(
        incident_id=incident.id
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "incident_data" in result

    data = result["incident_data"]

    assert data["incident_id"] == incident.id
    assert data["store_number"] == incident.store_number
    assert data["incident_type"] == incident.incident_type.value
    assert data["severity"] == incident.severity.value
    assert data["status"] == incident.status.value
    assert data["reporter_employee_id"] == incident.reporter_employee_id


@pytest.mark.anyio
async def test_get_incident_status_not_found(db_with_data, tool):
    """Non-existent incident raises error."""

    request = GetIncidentStatusInput(
        incident_id="INC-NOT-EXIST"
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)
