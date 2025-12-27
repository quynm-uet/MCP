import pathlib
import pytest

from mcp_core.db.database import InMemoryDatabase

from mcp_tools_library.sandbox_food_store.tools.safety_api_initiate_workers_comp import (
    InitiateWorkersCompTool,
    InitiateWorkersCompInput,
)
from mcp_tools_library.sandbox_food_store.models import (
    SafetyIncident,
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
    return InitiateWorkersCompTool()


@pytest.mark.anyio
async def test_initiate_workers_comp_success(db_with_data, tool):
    """Successfully initiates workers comp for workplace injury."""

    incident = next(
        (
            i for i in db_with_data.get_all(SafetyIncident)
            if i.incident_type == IncidentType.WORKPLACE_INJURY
            and not i.workers_comp_initiated
        ),
        None,
    )

    assert incident is not None, "Sanity check failed: no suitable workplace injury incident found"

    request = InitiateWorkersCompInput(
        incident_id=incident.id,
        employee_id=incident.injured_employee_id or "EMP-00067890",
    )

    result = await tool.run_with_validation(db_with_data, request)

    assert result["success"] is True
    assert result["claim_reference"].startswith("WC-")

    updated = db_with_data.get_by_id(SafetyIncident, incident.id)

    assert updated.workers_comp_initiated is True
    assert updated.injured_employee_id == request.employee_id


@pytest.mark.anyio
async def test_initiate_workers_comp_incident_not_found(db_with_data, tool):
    """Fails when incident does not exist."""

    request = InitiateWorkersCompInput(
        incident_id="INC-NOT-EXIST",
        employee_id="EMP-00067890",
    )

    with pytest.raises(tool.ExecutionError, match="not found"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_initiate_workers_comp_wrong_incident_type(db_with_data, tool):
    """Fails when incident is not a workplace injury."""

    incident = next(
        (
            i for i in db_with_data.get_all(SafetyIncident)
            if i.incident_type != IncidentType.WORKPLACE_INJURY
        ),
        None,
    )

    assert incident is not None, "Sanity check failed: no non-injury incident found"

    request = InitiateWorkersCompInput(
        incident_id=incident.id,
        employee_id="EMP-00067890",
    )

    with pytest.raises(tool.ExecutionError, match="workplace"):
        await tool.run_with_validation(db_with_data, request)


@pytest.mark.anyio
async def test_initiate_workers_comp_already_initiated(db_with_data, tool):
    """Fails when workers comp already initiated."""

    incident = next(
        (
            i for i in db_with_data.get_all(SafetyIncident)
            if i.incident_type == IncidentType.WORKPLACE_INJURY
        ),
        None,
    )

    assert incident is not None, "Sanity check failed: no workplace injury incident found"

    incident.workers_comp_initiated = True

    request = InitiateWorkersCompInput(
        incident_id=incident.id,
        employee_id="EMP-00067890",
    )

    with pytest.raises(tool.ExecutionError, match="already"):
        await tool.run_with_validation(db_with_data, request)
