from typing import Type, Optional
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import (
    Account,
    Asset,
    SafetyIncident,
    SafetyIncidentStatus,
)


class GetComplianceStatusInput(BaseModel):
    """Input model for retrieving store compliance status."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number to retrieve compliance status for.",
        examples=["STR-00001234"],
    )


class GetComplianceStatusOutput(BaseModel):
    """Output model for store compliance status."""

    model_config = ConfigDict(extra="forbid")
    

    last_inspection_date: Optional[datetime] = Field(
        None,
        description="Date of the last health inspection.",
        examples=["2025-10-15T00:00:00Z"],
    )
    inspection_score: Optional[int] = Field(
        None,
        description="Most recent health inspection score.",
        examples=[92],
    )
    open_violations: int = Field(
        ...,
        description="Number of unresolved food safety violations.",
        examples=[2],
    )
    permit_status: str = Field(
        ...,
        description="Current permit status (derived).",
        examples=["valid"],
    )


class GetComplianceStatusTool(Tool):
    """Retrieve overall food safety compliance status for a store."""

    @property
    def name(self) -> str:
        return "food_safety_api_get_compliance_status"

    @property
    def description(self) -> str:
        return (
            "Retrieves overall food safety compliance status for a store, "
            "including last inspection data, open violations, and permit status."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetComplianceStatusInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetComplianceStatusOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: GetComplianceStatusInput,
    ) -> GetComplianceStatusOutput:

        asset = next(
            (
                a for a in db.get_all(Asset)
                if a.store_number == request.store_number
            ),
            None,
        )

        if asset is None:
            raise Tool.ExecutionError(
                f"Store {request.store_number} not found"
            )

        account = db.get_by_id(Account, asset.account_id)

        if account is None:
            raise Tool.ExecutionError(
                f"Account {asset.account_id} not found"
            )

        open_violations = sum(
            1
            for incident in db.get_all(SafetyIncident)
            if incident.store_number == request.store_number
            and incident.status != SafetyIncidentStatus.CLOSED
        )

        permit_status = "valid" if open_violations == 0 else "suspended"

        return GetComplianceStatusOutput(
            last_inspection_date=account.last_health_inspection_date,
            inspection_score=account.health_inspection_score,
            open_violations=open_violations,
            permit_status=permit_status,
        )
