from typing import Optional, Type

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import SafetyIncident


class GetIncidentStatusInput(BaseModel):
    """Input model for retrieving safety incident status."""

    model_config = ConfigDict(extra="forbid")

    incident_id: str = Field(
        ...,
        description="Safety incident ID.",
        examples=["INC-00012345"],
    )


class IncidentData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident_id: str = Field(
        ...,
        description="Unique safety incident identifier.",
        examples=["INC-1A2B3C4D"],
    )

    store_number: str = Field(
        ...,
        description="Store number where the incident occurred.",
        examples=["STR-00001234"],
    )

    incident_type: str = Field(
        ...,
        description="Type of safety incident.",
        examples=["workplace_injury"],
    )

    severity: str = Field(
        ...,
        description="Severity level of the incident.",
        examples=["minor"],
    )

    status: str = Field(
        ...,
        description="Current incident status.",
        examples=["reported"],
    )

    reporter_employee_id: str = Field(
        ...,
        description="Employee ID of the incident reporter.",
        examples=["EMP-00012345"],
    )

    injured_employee_id: Optional[str] = Field(
        None,
        description="Employee ID of the injured employee, if applicable.",
        examples=["EMP-00067890"],
    )

    incident_date: str = Field(
        ...,
        description="ISO-8601 timestamp when the incident occurred.",
        examples=["2025-12-10T14:30:00Z"],
    )

    workers_comp_initiated: bool = Field(
        ...,
        description="Whether workers compensation was initiated.",
        examples=[False],
    )


class GetIncidentStatusOutput(BaseModel):
    """Output model containing safety incident data."""

    model_config = ConfigDict(extra="forbid")

    incident_data: IncidentData = Field(
        ...,
        description="Safety incident details.",
        examples=[
            {
                "incident_id": "INC-1A2B3C4D",
                "store_number": "STR-00001234",
                "incident_type": "workplace_injury",
                "severity": "minor",
                "status": "reported",
                "reporter_employee_id": "EMP-00012345",
                "injured_employee_id": "EMP-00067890",
                "incident_date": "2025-12-10T14:30:00Z",
                "workers_comp_initiated": False,
            }
        ],
    )


class GetIncidentStatusTool(Tool):
    """Retrieve current status of a safety incident."""

    @property
    def name(self) -> str:
        return "safety_api_get_incident_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves current status of a safety incident including investigation notes and corrective actions."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetIncidentStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetIncidentStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetIncidentStatusInput,
    ) -> GetIncidentStatusOutput:

        incident = next(
            (i for i in db.get_all(SafetyIncident) if i.id == request.incident_id),
            None,
        )

        if not incident:
            raise Tool.ExecutionError(
                f"Safety incident '{request.incident_id}' was not found."
            )

        incident_data = IncidentData(
            incident_id=incident.id,
            store_number=incident.store_number,
            incident_type=incident.incident_type.value,
            severity=incident.severity.value,
            status=incident.status.value,
            reporter_employee_id=incident.reporter_employee_id,
            injured_employee_id=incident.injured_employee_id,
            incident_date=incident.incident_date.isoformat(),
            workers_comp_initiated=incident.workers_comp_initiated,
        )

        return GetIncidentStatusOutput(
            incident_data=incident_data
        )
