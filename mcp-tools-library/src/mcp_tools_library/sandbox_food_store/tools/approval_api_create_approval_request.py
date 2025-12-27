from typing import Type, Optional
from datetime import datetime, timezone
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import (
    ApprovalRequest,
    ApprovalStatus,
    ApprovalRequestType,
    Employee,
)

FIXED_CURRENT_TIME = datetime(2025, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


class CreateApprovalRequestInput(BaseModel):
    """Input model for creating an approval request."""

    model_config = ConfigDict(extra="forbid")

    request_type: ApprovalRequestType = Field(
        ...,
        description=(
            "Type of approval request being submitted. "
            "Determines the approval workflow and required authorization level."
        ),
        examples=["repair_cost"],
    )

    requester_id: str = Field(
        ...,
        description=(
            "Employee ID of the person submitting the approval request."
        ),
        examples=["EMP-00012345"],
    )

    approver_id: str = Field(
        ...,
        description=(
            "Employee ID of the designated approver responsible for reviewing the request."
        ),
        examples=["EMP-00067890"],
    )

    amount: Optional[Decimal] = Field(
        None,
        description=(
            "Optional monetary amount associated with the request. "
            "Used to determine approval thresholds and escalation rules."
        ),
        examples=[1500.00],
    )

    case_id: Optional[str] = Field(
        None,
        description=(
            "Optional reference to a related case, incident, or service request."
        ),
        examples=["500Xx000004ABC1"],
    )

    details: Optional[str] = Field(
        None,
        description=(
            "Optional free-text details providing additional context for the approval request."
        ),
        examples=["Espresso machine repair - compressor replacement"],
    )


class CreateApprovalRequestOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    approval_id: str = Field(
        ...,
        description="Generated approval ID in format APR-########.",
    )
    status: ApprovalStatus = Field(
        ...,
        description="Initial status (pending_store_manager or pending_district_manager based on amount).",
    )


class CreateApprovalRequestTool(Tool):
    @property
    def name(self) -> str:
        return "approval_api_create_approval_request"

    @property
    def description(self) -> str:
        return (
            "Creates a new approval request for costs, equipment replacement, time corrections, "
            "or other items requiring management authorization."
        )

    @property
    def request_model(self) -> Type[BaseModel]:
        return CreateApprovalRequestInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return CreateApprovalRequestOutput

    async def run(
        self, db: InMemoryDatabase, request: CreateApprovalRequestInput
    ) -> CreateApprovalRequestOutput:
        requester = db.get_by_id(Employee, request.requester_id)
        approver = db.get_by_id(Employee, request.approver_id)
        if requester is None or approver is None:
            raise Tool.ExecutionError("Requester or approver not found.")

        existing = db.get_all(ApprovalRequest)
        existing_ids = {a.id for a in existing}
        approval_id = self._generate_approval_id(existing_ids)

        initial_status = ApprovalStatus.PENDING_STORE_MANAGER
        if request.amount is not None:
            if request.amount > Decimal("2500"):
                initial_status = ApprovalStatus.PENDING_DISTRICT_MANAGER

        approval_request = ApprovalRequest(
            id=approval_id,
            request_type=request.request_type,
            requester_employee_id=request.requester_id,
            approver_employee_id=request.approver_id,
            case_id=request.case_id,
            amount=request.amount,
            status=initial_status,
            created_date=FIXED_CURRENT_TIME,
            decision_date=None,
        )


        db.create(approval_request)

        return CreateApprovalRequestOutput(
            approval_id=approval_id,
            status=initial_status,
        )

    def _generate_approval_id(self, existing_ids: set[str]) -> str:
        """Generate unique approval ID in format APR-########."""
        i = 0
        while True:
            candidate = f"APR-{i:08d}"
            if candidate not in existing_ids:
                return candidate
            i += 1
