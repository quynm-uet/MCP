from typing import Type
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import (
    SafetyIncident,
    IncidentType,
    Employee,
)


class InitiateWorkersCompInput(BaseModel):
    """Input model for initiating workers compensation."""

    model_config = ConfigDict(extra="forbid")

    incident_id: str = Field(
        ...,
        description="Safety incident ID.",
        examples=["INC-00012345"],
    )

    employee_id: str = Field(
        ...,
        description="Employee ID for workers compensation claim.",
        examples=["EMP-00067890"],
    )


class InitiateWorkersCompOutput(BaseModel):
    """Output model for workers compensation initiation."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="Whether workers compensation was successfully initiated.",
        examples=[True],
    )

    claim_reference: str = Field(
        ...,
        description="Generated workers compensation claim reference.",
        examples=["WC-9F3A12BC"],
    )


class InitiateWorkersCompTool(Tool):
    """Initiate workers compensation claim for a workplace injury incident."""

    @property
    def name(self) -> str:
        return "safety_api_initiate_workers_comp"

    @property
    def description(self) -> str:
        return (
            "Initiates the workers' compensation claim process for a workplace injury incident. "
            "Links to the incident record."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return InitiateWorkersCompInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return InitiateWorkersCompOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: InitiateWorkersCompInput,
    ) -> InitiateWorkersCompOutput:

        incident = next(
            (i for i in db.get_all(SafetyIncident) if i.id == request.incident_id),
            None,
        )

        if not incident:
            raise Tool.ExecutionError(
                f"Safety incident '{request.incident_id}' was not found."
            )

        if incident.incident_type != IncidentType.WORKPLACE_INJURY:
            raise Tool.ExecutionError(
                "Workers compensation can only be initiated for workplace injury incidents."
            )

        if incident.workers_comp_initiated:
            raise Tool.ExecutionError(
                "Workers compensation has already been initiated for this incident."
            )

        employee = next(
            (e for e in db.get_all(Employee) if e.employee_id == request.employee_id),
            None,
        )

        if not employee:
            raise Tool.ExecutionError(
                f"Employee '{request.employee_id}' was not found."
            )

        incident.workers_comp_initiated = True
        db.update(incident)

        # Generate unique claim reference
        existing_incidents = db.get_all(SafetyIncident)
        counter = len([i for i in existing_incidents if i.workers_comp_initiated]) + 1
        claim_reference = f"WC-{counter:06d}"

        return InitiateWorkersCompOutput(
            success=True,
            claim_reference=claim_reference,
        )
