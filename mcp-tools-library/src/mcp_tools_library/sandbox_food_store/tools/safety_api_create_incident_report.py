from datetime import datetime, timezone
from typing import Type, Optional
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import (
    SafetyIncident,
    IncidentType,
    SafetyIncidentSeverity,
    SafetyIncidentStatus,
    Account,
    Contact,
)

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class CreateIncidentReportInput(BaseModel):
    """Input model for creating a safety incident report."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store where the incident occurred.",
        examples=["STR-00001234"],
    )

    incident_type: IncidentType = Field(
        ...,
        description="Type of safety incident.",
        examples=["workplace_injury", "near_miss"],
    )

    severity: SafetyIncidentSeverity = Field(
        ...,
        description="Severity of the incident.",
        examples=["minor", "moderate", "serious"],
    )

    description: str = Field(
        ...,
        description="Detailed description of the incident.",
        examples=["Partner slipped on wet floor, minor ankle sprain"],
    )

    reporter_employee_id: str = Field(
        ...,
        description="Employee ID of the incident reporter.",
        examples=["EMP-00012345"],
    )

    injured_employee_id: Optional[str] = Field(
        None,
        description="Employee ID of injured employee, if applicable.",
        examples=["EMP-00067890"],
    )


class CreateIncidentReportOutput(BaseModel):
    """Output model for safety incident creation."""

    model_config = ConfigDict(extra="forbid")

    incident_id: str = Field(
        ...,
        description="Generated incident identifier.",
        examples=["INC-1A2B3C4D"],
    )

    status: SafetyIncidentStatus = Field(
        ...,
        description="Initial incident status.",
        examples=["reported"],
    )


class CreateIncidentReportTool(Tool):
    """
    Creates a safety incident report in the internal EHS system.

    This tool only records the incident and does NOT automatically
    initiate workers compensation.
    """

    @property
    def name(self) -> str:
        return "safety_api_create_incident_report"

    @property
    def description(self) -> str:
        return (
            "Creates a safety incident report for workplace injuries, near misses, or other safety events. "
            "Triggers appropriate notifications based on severity."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateIncidentReportInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateIncidentReportOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CreateIncidentReportInput,
    ) -> CreateIncidentReportOutput:

        store = next(
            (a for a in db.get_all(Account) if a.account_number == request.store_number),
            None,
        )
        if not store:
            raise Tool.ExecutionError("Store not found.")

        reporter = next(
            (
                c for c in db.get_all(Contact)
                if c.employee_id == request.reporter_employee_id
            ),
            None,
        )
        if not reporter:
            raise Tool.ExecutionError("Reporter employee not found.")

        if request.injured_employee_id:
            injured = next(
                (
                    c for c in db.get_all(Contact)
                    if c.employee_id == request.injured_employee_id
                ),
                None,
            )
            if not injured:
                raise Tool.ExecutionError("Injured employee not found.")

        if (
            request.incident_type == IncidentType.WORKPLACE_INJURY
            and not request.injured_employee_id
        ):
            raise Tool.ExecutionError(
                "Injured employee must be provided for workplace injury."
            )

        existing_ids = {
            i.id for i in db.get_all(SafetyIncident)
        }

        counter = 1
        while True:
            incident_id = f"INC-{counter:06d}"
            if incident_id not in existing_ids:
                break
            counter += 1

        incident = SafetyIncident(
            id=incident_id,
            store_number=request.store_number,
            incident_type=request.incident_type,
            severity=request.severity,
            reporter_employee_id=request.reporter_employee_id,
            injured_employee_id=request.injured_employee_id,
            incident_date=FIXED_CURRENT_TIME,
            status=SafetyIncidentStatus.REPORTED,
            workers_comp_initiated=False,
        )

        db.create(incident)

        return CreateIncidentReportOutput(
            incident_id=incident_id,
            status=SafetyIncidentStatus.REPORTED,
        )
