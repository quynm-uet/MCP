from typing import Type, Optional
from datetime import datetime, timezone

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import ApprovalRequest, ApprovalStatus, Case

FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class ProcessApprovalInput(BaseModel):
    """Input model for processing an approval request decision."""

    model_config = ConfigDict(extra="forbid")

    approval_id: str = Field(
        ...,
        description=(
            "Unique identifier of the approval request being processed."
        ),
        examples=["APR-00012345"],
    )

    approver_id: str = Field(
        ...,
        description=(
            "Employee ID of the approver making the decision."
        ),
        examples=["EMP-00067890"],
    )

    decision: str = Field(
        ...,
        description=(
            "Decision taken on the approval request "
            "(for example: approved or rejected)."
        ),
        examples=["approved"],
    )

    comments: Optional[str] = Field(
        None,
        description=(
            "Optional comments or justification provided by the approver."
        ),
        examples=["Approved - within budget and necessary for operations"],
    )


class ProcessApprovalOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = Field(
        ...,
        description="True if approval was processed successfully.",
    )
    new_status: ApprovalStatus = Field(
        ...,
        description="Updated approval status (approved or denied).",
    )
    case_id: Optional[str] = Field(
        None,
        description="Linked case ID if applicable.",
    )


class ProcessApprovalTool(Tool):
    @property
    def name(self) -> str:
        return "approval_api_process_approval"

    @property
    def description(self) -> str:
        return (
            "Processes a pending approval request by recording the approver's decision. "
            "Updates the approval status and linked case accordingly."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return ProcessApprovalInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return ProcessApprovalOutput

    async def run(self, db: InMemoryDatabase, request: ProcessApprovalInput) -> ProcessApprovalOutput:
        if request.decision not in ("approved", "denied"):
            raise Tool.ExecutionError("Invalid decision value (must be 'approved' or 'denied').")

        approval_request = db.get_by_id(ApprovalRequest, request.approval_id)
        if approval_request is None:
            raise Tool.ExecutionError("Approval request not found.")

        if getattr(approval_request, "approver_employee_id", None) != request.approver_id:
            raise Tool.ExecutionError("Approver does not have authority for this request.")

        new_status = ApprovalStatus.APPROVED if request.decision == "approved" else ApprovalStatus.DENIED

        approval_request.status = new_status
        approval_request.decision_date = FIXED_CURRENT_TIME

        if request.comments is not None:
            if hasattr(approval_request, "comments"):
                setattr(approval_request, "comments", request.comments)
            elif hasattr(approval_request, "decision_comments"):
                setattr(approval_request, "decision_comments", request.comments)
            elif hasattr(approval_request, "notes"):
                notes = getattr(approval_request, "notes")
                if notes is None:
                    setattr(approval_request, "notes", [request.comments])
                elif isinstance(notes, list):
                    notes.append(request.comments)
                elif isinstance(notes, str):
                    setattr(approval_request, "notes", (notes + "\n" + request.comments).strip())

        db.update(approval_request)

        case_id = getattr(approval_request, "case_id", None)
        if case_id:
            case = db.get_by_id(Case, case_id)
            if case is not None and hasattr(case, "approval_status"):
                case.approval_status = new_status
                db.update(case)

        return ProcessApprovalOutput(
            success=True,
            new_status=new_status,
            case_id=case_id,
        )
