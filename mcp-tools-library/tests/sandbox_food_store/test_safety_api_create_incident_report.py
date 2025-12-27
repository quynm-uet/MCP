import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.safety_api_create_incident_report import (
    CreateIncidentReportTool,
    CreateIncidentReportInput,
)

from mcp_tools_library.sandbox_food_store.models import (
    SafetyIncidentStatus,
    SafetyIncidentSeverity,
    IncidentType,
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
    return CreateIncidentReportTool()


@pytest.mark.anyio
async def test_create_incident_report_success(db_with_data, tool):
    """Successfully creates a safety incident report."""

    request = CreateIncidentReportInput(
        store_number="STR-00001234",
        incident_type=IncidentType.WORKPLACE_INJURY,
        severity=SafetyIncidentSeverity.MINOR,
        description="Partner slipped on wet floor, minor ankle sprain",
        reporter_employee_id="EMP-00012345",
        injured_employee_id="EMP-00067890",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert "incident_id" in result
    assert result["incident_id"].startswith("INC-")
    assert result["status"] == SafetyIncidentStatus.REPORTED.value


@pytest.mark.anyio
async def test_create_incident_report_without_injured_employee(db_with_data, tool):
    """Incident can be created without injured_employee_id."""

    request = CreateIncidentReportInput(
        store_number="STR-00001234",
        incident_type=IncidentType.NOT_APPLICABLE,
        severity=SafetyIncidentSeverity.MINOR,
        description="Box nearly fell from shelf, no injuries",
        reporter_employee_id="EMP-00012345",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["incident_id"].startswith("INC-")
    assert result["status"] == SafetyIncidentStatus.REPORTED.value
