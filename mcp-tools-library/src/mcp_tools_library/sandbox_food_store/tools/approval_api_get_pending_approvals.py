from typing import Type
from datetime import datetime, timezone

from pydantic import BaseModel, Field, ConfigDict

from mcp_core import InMemoryDatabase, Tool
from ..models import ApprovalRequest


class GetPendingApprovalsInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    approver_id: str = Field(
        ...,
        description=(
            "Employee ID of the designated approver responsible for reviewing the request."
        ),
        examples=["EMP-00067890"],
    )


class GetPendingApprovalsOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pending_approvals: list[dict] = Field(
        ...,
        description="Array of approval_requests records with status containing 'pending'.",
    )


class GetPendingApprovalsTool(Tool):
    @property
    def name(self) -> str:
        return "approval_api_get_pending_approvals"

    @property
    def description(self) -> str:
        return "Retrieves all pending approval requests assigned to a specific approver."

    @property
    def request_model(self) -> Type[BaseModel]:
        return GetPendingApprovalsInput

    @property
    def output_model(self) -> Type[BaseModel]:
        return GetPendingApprovalsOutput

    async def run(
        self, db: InMemoryDatabase, request: GetPendingApprovalsInput
    ) -> GetPendingApprovalsOutput:
        all_approvals = db.get_all(ApprovalRequest)

        def status_value(obj) -> str:
            s = getattr(obj, "status", None)
            if s is None:
                return ""
            return getattr(s, "value", s)

        def created_dt(obj) -> datetime:
            dt = getattr(obj, "created_date", None)
            if isinstance(dt, datetime):
                return dt
            return datetime.min.replace(tzinfo=timezone.utc)

        pending = [
            a
            for a in all_approvals
            if getattr(a, "approver_employee_id", None) == request.approver_id
            and status_value(a).startswith("pending")
        ]

        pending.sort(key=created_dt)

        pending_approvals = []
        for a in pending:
            data = a.model_dump(mode="json")
            pending_approvals.append(
                {
                    "id": data.get("id"),
                    "request_type": data.get("request_type"),
                    "requester_employee_id": data.get("requester_employee_id"),
                    "approver_employee_id": data.get("approver_employee_id"),
                    "case_id": data.get("case_id"),
                    "amount": data.get("amount"),
                    "status": data.get("status"),
                    "created_date": data.get("created_date"),
                    "decision_date": data.get("decision_date"),
                }
            )

        return GetPendingApprovalsOutput(pending_approvals=pending_approvals)
