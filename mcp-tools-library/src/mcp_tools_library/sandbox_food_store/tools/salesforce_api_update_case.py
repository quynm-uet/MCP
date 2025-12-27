from typing import Type, Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

from mcp_core import InMemoryDatabase, Tool
from ..models import (
    Case,
    CaseStatus,
    CasePriority,
    ApprovalStatus,
    ResolutionCategory,
)

# Fixed time for repeatability
FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class UpdateCaseInput(BaseModel):
    """Input model for update_case tool."""

    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(
        ...,
        description="Case identifier",
        examples=["500Xx000004ABC1"],
    )
    status: Optional[CaseStatus] = Field(
        None,
        description="Updated case status.",
        examples=["In Progress"],
    )
    priority: Optional[CasePriority] = Field(
        None,
        description="Updated case priority.",
        examples=["Critical"],
    )
    work_order_id: Optional[str] = Field(
        None,
        description="Work order ID reference.",
        examples=["WO-00012345"],
    )
    approval_status: Optional[ApprovalStatus] = Field(
        None,
        description="Updated approval status.",
        examples=["approved"],
    )
    resolution_category: Optional[ResolutionCategory] = Field(
        None,
        description="Resolution category when resolving case.",
        examples=["vendor_repaired"],
    )
    vendor_dispatched: Optional[bool] = Field(
        None,
        description="Whether vendor has been dispatched.",
        examples=[True],
    )
    notes: Optional[str] = Field(
        None,
        description="Additional notes to add to case.",
        examples=["Vendor dispatched, ETA 2 hours"],
    )


class UpdateCaseOutput(BaseModel):
    """Output model for update_case tool."""

    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="True if case was updated successfully.",
    )
    case_number: str = Field(
        ...,
        description="Case number for reference.",
    )


class UpdateCaseTool(Tool):
    """Tool for updating an existing case in Salesforce Service Cloud."""

    @property
    def name(self) -> str:
        return "salesforce_api_update_case"

    @property
    def description(self) -> str:
        return (
            "Updates fields on an existing case including status, priority, work order reference, "
            "approval status, and resolution details."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return UpdateCaseInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return UpdateCaseOutput

    async def run(self, db: InMemoryDatabase, request: UpdateCaseInput) -> UpdateCaseOutput:
        case = db.get_by_id(Case, request.case_id)
        if case is None:
            raise Tool.ExecutionError("Case not found.")

        updated_any = False

        if request.status is not None:
            case.status = request.status
            updated_any = True
            if request.status == CaseStatus.RESOLVED:
                case.closed_date = FIXED_CURRENT_TIME
            if request.status == CaseStatus.CLOSED:
                case.closed_date = FIXED_CURRENT_TIME

        if request.priority is not None:
            case.priority = request.priority
            updated_any = True

        if request.work_order_id is not None:
            case.work_order_id = request.work_order_id
            updated_any = True

        if request.approval_status is not None:
            case.approval_status = request.approval_status
            updated_any = True

        if request.resolution_category is not None:
            case.resolution_category = request.resolution_category
            updated_any = True

        if request.vendor_dispatched is not None:
            case.vendor_dispatched = request.vendor_dispatched
            updated_any = True

        if request.notes is not None:
            if hasattr(case, "notes"):
                existing_notes = getattr(case, "notes", None)
                if existing_notes is None:
                    setattr(case, "notes", [request.notes])
                elif isinstance(existing_notes, list):
                    existing_notes.append(request.notes)
                elif isinstance(existing_notes, str):
                    setattr(case, "notes", (existing_notes + "\n" + request.notes).strip())
                else:
                    raise Tool.ExecutionError("Invalid field values.")
            updated_any = True

        if not updated_any:
            raise Tool.ExecutionError("Invalid field values.")

        db.update(case)

        return UpdateCaseOutput(
            success=True,
            case_number=case.case_number,
        )
