from typing import Optional, List, Type
from pydantic import BaseModel, ConfigDict, Field
from mcp_core import Tool
from mcp_core.db.database import InMemoryDatabase

from ..models import Case, CaseType, CaseStatus


class CheckOpenCasesInput(BaseModel):
    """Input model for checking open cases."""

    model_config = ConfigDict(extra="forbid")

    store_number: str = Field(
        ...,
        description="Store number.",
        examples=["STR-00001234"],
    )
    asset_id: Optional[str] = Field(
        None,
        description="Asset ID to filter by.",
        examples=["AST-00012345"],
    )
    case_type: Optional[CaseType] = Field(
        None,
        description="Case type to filter by.",
        examples=["Facilities & Equipment"],
    )


class CheckOpenCasesOutput(BaseModel):
    """Output model for open cases search."""

    model_config = ConfigDict(extra="forbid")

    open_cases: List[dict] = Field(
        ...,
        description="List of matching open cases.",
    )


class CheckOpenCasesTool(Tool):
    """Check for existing open cases to prevent duplicates."""

    @property
    def name(self) -> str:
        return "check_open_cases"

    @property
    def description(self) -> str:
        return "Searches for open cases matching criteria to prevent duplicate case creation. " \
        "Can filter by store, asset, and case type."

    @property
    def request_model(self) -> Type[BaseModel]:
        return CheckOpenCasesInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CheckOpenCasesOutput

    async def run(
        self,
        db: InMemoryDatabase,
        request: CheckOpenCasesInput,
    ) -> CheckOpenCasesOutput:

        cases = db.get_all(Case)

        store_cases = [
            c for c in cases
            if c.store_number == request.store_number
        ]

        if not store_cases:
            raise Tool.ExecutionError(
                f"Store '{request.store_number}' not found."
            )

        open_cases = [
            c for c in store_cases
            if c.status not in (
                CaseStatus.RESOLVED,
                CaseStatus.CLOSED,
            )
        ]

        if request.asset_id:
            open_cases = [
                c for c in open_cases
                if c.equipment_asset_id == request.asset_id
            ]

        if request.case_type:
            open_cases = [
                c for c in open_cases
                if c.type == request.case_type
            ]

        return CheckOpenCasesOutput(
            open_cases=[
                {
                    "id": c.id,
                    "case_number": c.case_number,
                    "type": c.type,
                    "priority": c.priority,
                    "status": c.status,
                    "created_date": c.created_date,
                }
                for c in open_cases
            ]
        )
